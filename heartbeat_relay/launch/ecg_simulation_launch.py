from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, TextSubstitution
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # 声明一个可配置的启动参数，用于设定病人2的心率
    config = os.path.join(              # 找到参数文件的完整路径
      get_package_share_directory('learning_launch'),
      'config',
      'monitor_config.yaml'
      )

    return LaunchDescription([
        # 启动病人1的监护仪，心率固定为80
        Node(
            package='heartbeat_relay',
            executable='monitor',
            name='patient1_monitor',
            # namespace='patient1',
            parameters=[{'patient_id':1},{'re_mode':1}],
            output='screen'
        ),
        # 启动病人2的监护仪，心率由启动参数决定
        Node(
            package='heartbeat_relay',
            executable='monitor',
            name='patient2_monitor',
            # namespace='patient2',
            # parameters=[{'heart_rate': LaunchConfiguration('patient2_heart_rate')}],
            parameters=[config],
            output='screen'
        ),
        # 启动4个护士站
        Node(
            package='heartbeat_relay',
            executable='nurse',
            name='nurse_station_1',
            parameters=[{'nurse_id':1},{'monitor_num':2}],
            output='screen'
        ),
        Node(
            package='heartbeat_relay',
            executable='nurse',
            name='nurse_station_2',
            parameters=[{'nurse_id':2},{'monitor_num':2}],
            output='screen'
        ),
        Node(
            package='heartbeat_relay',
            executable='nurse',
            name='nurse_station_3',
            parameters=[{'nurse_id':3},{'monitor_num':2}],
            output='screen'
        ),
        Node(
            package='heartbeat_relay',
            executable='nurse',
            name='nurse_station_4',
            parameters=[{'nurse_id':4},{'monitor_num':2}],
            output='screen'
        )
    ])