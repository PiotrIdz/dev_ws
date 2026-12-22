#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <locale>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include <gz/common/Console.hh>
#include <gz/msgs/boolean.pb.h>
#include <gz/msgs/empty.pb.h>
#include <gz/msgs/marker.pb.h>
#include <gz/msgs/Utility.hh>
#include <gz/plugin/Register.hh>
#include <gz/sim/components/ContactSensorData.hh>
#include <gz/sim/components/Pose.hh>
#include <gz/sim/components/Collision.hh>
#include <gz/sim/components/LinearVelocityCmd.hh>
#include <gz/sim/EventManager.hh>
#include <gz/sim/Link.hh>
#include <gz/sim/Joint.hh>
#include <gz/sim/Model.hh>
#include <gz/sim/SdfEntityCreator.hh>
#include <gz/sim/System.hh>
#include <gz/sim/Util.hh>
#include <gz/transport/Node.hh>
#include <sdf/Root.hh>

namespace rws
{
class PaintballTrial : public gz::sim::System,
  public gz::sim::ISystemConfigure,
  public gz::sim::ISystemPreUpdate,
  public gz::sim::ISystemPostUpdate
{
  using Entity = gz::sim::Entity;
  using Point = gz::math::Vector3d;
  using Marker = gz::msgs::Marker;
  using Duration = std::chrono::steady_clock::duration;

public:
  void Configure(const Entity &entity, const std::shared_ptr<const sdf::Element> &config,
    gz::sim::EntityComponentManager &ecm, gz::sim::EventManager &events) override
  {
    model = gz::sim::Model(entity);
    world = gz::sim::worldEntity(ecm);
    for (const auto *name : {"turret_yaw_joint", "gun_pitch_joint", "sensor_pitch_joint"}) {
      gz::sim::Joint(model.JointByName(ecm, name)).EnablePositionCheck(ecm);
    }
    creator = std::make_unique<gz::sim::SdfEntityCreator>(ecm, events);
    muzzleOffset = config->Get<gz::math::Pose3d>("muzzle_offset");
    cameraOffset = config->Get<gz::math::Pose3d>("camera_offset");
    if (const char *path = std::getenv("RWS_TRIAL_CSV")) {
      csvPath = path;
    }
    if (csvPath.empty()) {
      csvPath = "paintball_measurements.csv";
    }
    if (const char *target = std::getenv("RWS_TRIAL_TARGET")) {
      targetName = target;
    }
    node.Advertise("/rws/paintball/launch", &PaintballTrial::RequestTrial, this);
  }

  void PreUpdate(const gz::sim::UpdateInfo &info,
    gz::sim::EntityComponentManager &ecm) override
  {
    if (info.paused) {
      return;
    }
    if (removeBall) {
      creator->RequestRemoveEntity(ball);
      ball = gz::sim::kNullEntity;
      removeBall = false;
    }
    if (velocityCommandActive) {
      ecm.RemoveComponent<gz::sim::components::LinearVelocityCmd>(ballLink);
      velocityCommandActive = false;
    }
    if (initializeVelocity) {
      // Apply once, after the physics engine has created the link.
      gz::sim::Link(ballLink).SetLinearVelocity(ecm, Point(12, 0, 0));
      initializeVelocity = false;
      velocityCommandActive = true;
    }
    if (ball == gz::sim::kNullEntity && launchRequested.exchange(false)) {
      Spawn(ecm, info.simTime);
    }
  }

  void PostUpdate(const gz::sim::UpdateInfo &info,
    const gz::sim::EntityComponentManager &ecm) override
  {
    if (info.paused || ball == gz::sim::kNullEntity || removeBall || initializeVelocity) {
      return;
    }
    const auto position = gz::sim::worldPose(ballLink, ecm).Pos();
    const auto *contacts = ecm.Component<gz::sim::components::ContactSensorData>(collision);
    if (contacts != nullptr && contacts->Data().contact_size() > 0) {
      const auto &contact = contacts->Data().contact(0);
      const Point impact = contact.position_size() > 0 ?
        gz::msgs::Convert(contact.position(0)) : position;
      trace.push_back(position);
      Draw(3, Marker::LINE_STRIP, trace, {1.0f, 0.35f, 0.03f});
      drawnResults = {3, 4};
      Draw(4, Marker::SPHERE, {impact}, {1.0f, 0.1f, 0.03f});
      gzmsg << "Paintball first contact at " << impact << ", trajectory samples: "
            << trace.size() << '\n';
      const auto &other = contact.collision1().id() == collision ?
        contact.collision2() : contact.collision1();
      auto entityName = gz::sim::scopedName(other.id(), ecm, "::", false);
      if (entityName.empty()) {
        entityName = other.name();
      }
      // A collision in this physics step can prevent the center from reaching the plane.
      const char *outcome = other.id() == targetEntity ? "target_contact" : "contact";
      Record(info.simTime, impact, entityName, outcome);
      removeBall = true;
      return;
    }
    if (targetCenter && !planeCrossing && previousPosition.X() < targetCenter->X() &&
      position.X() >= targetCenter->X())
    {
      const double fraction =
        (targetCenter->X() - previousPosition.X()) / (position.X() - previousPosition.X());
      planeCrossing = previousPosition + fraction * (position - previousPosition);
    }
    previousPosition = position;
    if (info.simTime - start > std::chrono::seconds(3)) {
      drawnResults = {3};
      gzwarn << "Paintball trial ended without contact at " << position << '\n';
      Record(info.simTime, position, "", "timeout");
      removeBall = true;
      return;
    }
    if (info.simTime - lastSample >= std::chrono::milliseconds(20)) {
      lastSample = info.simTime;
      trace.push_back(position);
      Draw(3, Marker::LINE_STRIP, trace, {1.0f, 0.35f, 0.03f});
    }
  }

private:
  bool RequestTrial(const gz::msgs::Empty &, gz::msgs::Boolean &reply)
  {
    launchRequested = true;
    reply.set_data(true);
    return true;
  }

  void Spawn(gz::sim::EntityComponentManager &ecm, Duration now)
  {
    const auto cradle = model.LinkByName(ecm, "cradle_link");
    const auto pod = model.LinkByName(ecm, "sensor_pod_link");
    if (cradle == gz::sim::kNullEntity || pod == gz::sim::kNullEntity) {
      gzwarn << "Paintball trial: gimbal links are unavailable\n";
      return;
    }

    sdf::Root sdf;
    const auto errors = sdf.LoadSdfString(R"(
      <sdf version="1.9">
        <model name="paintball_trial_ball">
          <link name="ball">
            <inertial>
              <mass>0.003</mass>
              <inertia><ixx>9.1e-8</ixx><iyy>9.1e-8</iyy><izz>9.1e-8</izz></inertia>
            </inertial>
            <collision name="surface">
              <geometry><sphere><radius>0.0087</radius></sphere></geometry>
            </collision>
            <visual name="ball">
              <geometry><sphere><radius>0.0087</radius></sphere></geometry>
              <material><diffuse>1 0.35 0.03 1</diffuse><emissive>1 0.35 0.03 1</emissive></material>
            </visual>
          </link>
        </model>
      </sdf>)");
    if (!errors.empty() || sdf.Model() == nullptr) {
      gzerr << "Paintball trial: cannot read the ball model\n";
      return;
    }

    jointPositions.clear();
    for (const auto *name : {"turret_yaw_joint", "gun_pitch_joint", "sensor_pitch_joint"}) {
      const gz::sim::Joint joint(model.JointByName(ecm, name));
      const auto angles = joint.Position(ecm);
      jointPositions.push_back(angles && !angles->empty() ? angles->front() : NAN);
    }
    const auto muzzle = gz::sim::worldPose(cradle, ecm) * muzzleOffset;
    const auto camera = gz::sim::worldPose(pod, ecm) * cameraOffset;
    targetEntity = gz::sim::kNullEntity;
    targetCenter.reset();
    planeCrossing.reset();
    cameraAngle.reset();
    if (!targetName.empty()) {
      const auto targets = gz::sim::entitiesFromScopedName(
        "camera_markers::markers::" + targetName, ecm, world);
      for (const auto target : targets) {
        if (ecm.Component<gz::sim::components::Collision>(target)) {
          targetEntity = target;
          targetCenter = gz::sim::worldPose(target, ecm).Pos();
          break;
        }
      }
      if (!targetCenter) {
        gzwarn << "Paintball trial: target collision unavailable: " << targetName << '\n';
        return;
      }
      const Point bearing = *targetCenter - camera.Pos();
      const Point direction = camera.Rot().RotateVector(Point::UnitX);
      cameraAngle = std::atan2(direction.Cross(bearing).Length(), direction.Dot(bearing));
    }
    const Point forward = muzzle.Rot().RotateVector(Point::UnitX);
    const Point origin = muzzle.Pos() + 0.02 * forward;
    ball = creator->CreateEntities(sdf.Model());
    creator->SetParent(ball, world);
    ecm.SetComponentData<gz::sim::components::Pose>(ball, {origin, muzzle.Rot()});
    ballLink = gz::sim::Model(ball).LinkByName(ecm, "ball");
    collision = gz::sim::Link(ballLink).Collisions(ecm).front();
    ecm.CreateComponent(collision, gz::sim::components::ContactSensorData());
    initializeVelocity = true;

    for (int id : drawnResults) {
      Marker marker;
      marker.set_ns("paintball_trial");
      marker.set_id(id);
      marker.set_action(Marker::DELETE_MARKER);
      node.Request("/marker", marker);
    }
    drawnResults.clear();
    Draw(1, Marker::LINE_STRIP,
      {camera.Pos(), camera.Pos() + 10 * camera.Rot().RotateVector(Point::UnitX)},
      {0.1f, 0.65f, 1.0f});
    Draw(2, Marker::LINE_STRIP, {muzzle.Pos(), muzzle.Pos() + 10 * forward},
      {1.0f, 0.9f, 0.05f});
    trace = {origin};
    previousPosition = origin;
    start = lastSample = now;
  }

  void Record(Duration end, const Point &position, const std::string &entity,
    const char *outcome) const
  {
    constexpr auto header =
      "sim_start_s,flight_s,yaw_rad,launcher_pitch_rad,camera_pitch_rad,"
      "outcome,contact_entity,x_world_m,y_world_m,z_world_m,trajectory_samples,"
      "target,target_x_m,target_y_m,target_z_m,camera_axis_error_rad,"
      "plane_status,plane_dy_m,plane_dz_m,plane_error_m";
    std::ifstream existing(csvPath);
    std::string firstLine;
    if (std::getline(existing, firstLine) && firstLine != header) {
      gzerr << "Incompatible trial CSV header in " << csvPath << '\n';
      return;
    }
    std::ofstream csv(csvPath, std::ios::app);
    csv.imbue(std::locale::classic());
    if (!csv) {
      gzerr << "Cannot write trial results to " << csvPath << '\n';
      return;
    }
    if (csv.tellp() == 0) {
      csv << header << '\n';
    }
    csv << std::setprecision(10) << std::chrono::duration<double>(start).count()
        << ',' << std::chrono::duration<double>(end - start).count();
    for (double angle : jointPositions) {
      csv << ',';
      if (std::isfinite(angle)) {
        csv << angle;
      }
    }
    csv << ',' << outcome << ",\"";
    for (char character : entity) {
      if (character == '"') {
        csv << '"';
      }
      csv << character;
    }
    csv << "\"," << position.X() << ',' << position.Y() << ',' << position.Z() << ','
        << trace.size() << ',' << targetName;
    if (targetCenter) {
      csv << ',' << targetCenter->X() << ',' << targetCenter->Y() << ',' << targetCenter->Z()
          << ',' << *cameraAngle;
      if (planeCrossing) {
        const Point error = *planeCrossing - *targetCenter;
        csv << ",crossed," << error.Y() << ',' << error.Z() << ','
            << std::hypot(error.Y(), error.Z());
      } else {
        csv << ',' << (std::string(outcome) == "target_contact" ?
          "target_contact_before_plane" : "not_reached") << ",,,";
      }
    } else {
      csv << ",,,,,no_target,,,";
    }
    csv << '\n';
    csv.flush();
    if (!csv) {
      gzerr << "Cannot save trial results to " << csvPath << '\n';
    }
  }

  void Draw(int id, Marker::Type type, const std::vector<Point> &points,
    const gz::math::Color &color)
  {
    Marker marker;
    marker.set_ns("paintball_trial");
    marker.set_id(id);
    marker.set_type(type);
    auto *material = marker.mutable_material();
    gz::msgs::Set(material->mutable_ambient(), color);
    gz::msgs::Set(material->mutable_diffuse(), color);
    gz::msgs::Set(material->mutable_emissive(), color);
    if (type == Marker::SPHERE) {
      gz::msgs::Set(marker.mutable_pose()->mutable_position(), points.front());
      gz::msgs::Set(marker.mutable_scale(), Point(0.09, 0.09, 0.09));
    } else {
      for (const auto &point : points) {
        gz::msgs::Set(marker.add_point(), point);
      }
    }
    node.Request("/marker", marker);
  }

  gz::sim::Model model;
  Entity world{gz::sim::kNullEntity};
  Entity ball{gz::sim::kNullEntity};
  Entity ballLink{gz::sim::kNullEntity};
  Entity collision{gz::sim::kNullEntity};
  std::unique_ptr<gz::sim::SdfEntityCreator> creator;
  gz::transport::Node node;
  std::atomic<bool> launchRequested{false};
  bool initializeVelocity{false};
  bool velocityCommandActive{false};
  bool removeBall{false};
  gz::math::Pose3d muzzleOffset;
  gz::math::Pose3d cameraOffset;
  std::string csvPath;
  std::string targetName;
  Entity targetEntity{gz::sim::kNullEntity};
  std::optional<Point> targetCenter;
  std::optional<Point> planeCrossing;
  std::optional<double> cameraAngle;
  Point previousPosition;
  std::vector<double> jointPositions;
  std::vector<Point> trace;
  std::vector<int> drawnResults;
  Duration start{};
  Duration lastSample{};
};
}  // namespace rws

GZ_ADD_PLUGIN(rws::PaintballTrial, gz::sim::System, gz::sim::ISystemConfigure,
  gz::sim::ISystemPreUpdate, gz::sim::ISystemPostUpdate)
