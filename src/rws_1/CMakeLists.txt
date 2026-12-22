cmake_minimum_required(VERSION 3.5)
project(rws_1)

# Default to C99
if(NOT CMAKE_C_STANDARD)
  set(CMAKE_C_STANDARD 99)
endif()

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(gz_sim_vendor REQUIRED)
find_package(gz-sim8 REQUIRED)
find_package(gz_transport_vendor REQUIRED)
find_package(gz-transport13 REQUIRED)
find_package(gz_plugin_vendor REQUIRED)
find_package(gz-plugin2 REQUIRED COMPONENTS register)

add_library(mgr_camera_pose SHARED src/camera_pose.cpp)
target_compile_features(mgr_camera_pose PRIVATE cxx_std_17)
target_link_libraries(mgr_camera_pose PRIVATE gz-sim8::gz-sim8 gz-plugin2::register)
install(TARGETS mgr_camera_pose LIBRARY DESTINATION lib)

add_library(rws_paintball_trial SHARED src/paintball_trial.cpp)
target_compile_features(rws_paintball_trial PRIVATE cxx_std_17)
target_link_libraries(rws_paintball_trial PRIVATE
  gz-sim8::gz-sim8 gz-transport13::gz-transport13 gz-plugin2::register
)
install(TARGETS rws_paintball_trial LIBRARY DESTINATION lib)
# uncomment the following section in order to fill in
# further dependencies manually.
# find_package(<dependency> REQUIRED)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # uncomment the line when a copyright and license is not present in all source files
  #set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # uncomment the line when this package is not in a git repo
  #set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

install(
  DIRECTORY config description launch worlds
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/check_camera_projection.py scripts/camera_preview.py scripts/center_camera.py
  DESTINATION lib/${PROJECT_NAME}
)
install(FILES scripts/camera_markers.py DESTINATION lib/${PROJECT_NAME})

ament_package()
