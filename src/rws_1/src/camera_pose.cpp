#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <gz/plugin/Register.hh>
#include <gz/sim/System.hh>
#include <gz/sim/Util.hh>
#include <gz/sim/components/Camera.hh>
#include <gz/sim/components/Name.hh>

namespace mgr {
class CameraPose final : public gz::sim::System, public gz::sim::ISystemPostUpdate
{
  std::ofstream out;
  gz::sim::Entity camera = gz::sim::kNullEntity;
  std::chrono::steady_clock::duration next{};
  const char *path = std::getenv("MGR_CAMERA_POSE");

 public:
  void PostUpdate(const gz::sim::UpdateInfo &info,
                  const gz::sim::EntityComponentManager &ecm) override
  {
    if (!path || info.paused || info.simTime < next)
      return;
    if (camera == gz::sim::kNullEntity) {
      ecm.Each<gz::sim::components::Camera, gz::sim::components::Name>(
        [this](const auto &id, const auto *, const auto *name) {
          if (name->Data() == "rws_camera") camera = id;
          return camera == gz::sim::kNullEntity;
        });
      if (camera == gz::sim::kNullEntity) return;
      out.open(path);
      out << "ns,x,y,z,fx,fy,fz\n" << std::setprecision(12);
    }
    const auto pose = gz::sim::worldPose(camera, ecm);
    const auto p = pose.Pos();
    const auto f = pose.Rot().RotateVector(gz::math::Vector3d::UnitX);
    out << std::chrono::duration_cast<std::chrono::nanoseconds>(info.simTime).count()
        << ',' << p.X() << ',' << p.Y() << ',' << p.Z()
        << ',' << f.X() << ',' << f.Y() << ',' << f.Z() << std::endl;
    next = info.simTime + std::chrono::milliseconds(5);
  }
};
}
GZ_ADD_PLUGIN(mgr::CameraPose, gz::sim::System, gz::sim::ISystemPostUpdate)
