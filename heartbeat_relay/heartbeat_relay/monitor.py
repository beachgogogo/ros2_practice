import rclpy
from rclpy.node import Node
from patient_interface.msg import PatientData
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy, DurabilityPolicy
import random
from datetime import datetime
from rcl_interfaces.msg import SetParametersResult

class Monitor(Node):
    def __init__(self):
        super().__init__('monitor')
        # 设置病床代号
        self.declare_parameter('patient_id', 2)
        self.declare_parameter('re_mode', 1)
        self.patient_id = self.get_parameter('patient_id').value
        self.re_mode = self.get_parameter('re_mode').value
        self.send_num = 0
        # 设置QoS和建立publisher
        self.cur_mode = self.re_mode
        if self.re_mode == 0:
            qos = QoSProfile( reliability=QoSReliabilityPolicy.BEST_EFFORT, \
                durability=QoSDurabilityPolicy.VOLATILE, depth=10 ) 
        elif self.re_mode == 1:
            qos = QoSProfile( reliability=QoSReliabilityPolicy.RELIABLE, \
		        durability=DurabilityPolicy.TRANSIENT_LOCAL, depth=1 ) 
        self.publisher_ = self.create_publisher(PatientData, f'monitor{self.patient_id}/ecg', qos)
        # self.publisher_ = self.create_publisher(PatientData, f'monitor{self.patient_id}/ecg', 10)
        self.add_on_set_parameters_callback(self.param_callback)
        self.get_logger().info('监护仪已启动，正在实时播报患者情况...')
        timer_period = 1.0  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def timer_callback(self):
        patient_data = PatientData()
        # patient_data.patient_id = random.randint(1,4)
        patient_data.patient_id = self.patient_id
        patient_data.heart_rate = random.randint(20,150)
        self.send_num = self.send_num + 1
        patient_data.send_num = self.send_num
        now = self.get_clock().now()
        patient_data.timestamp = now.to_msg()
        self.publisher_.publish(patient_data)
        self._log_formatted_data(patient_data)
        
    def _log_formatted_data(self, patient_data):
        """实际执行日志格式化"""
        sec = patient_data.timestamp.sec
        nanosec = patient_data.timestamp.nanosec
        dt = datetime.fromtimestamp(sec + nanosec/1e9)
        formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
        
        self.get_logger().info(f'id:"{patient_data.patient_id}" '
                              f'heart_rate:{patient_data.heart_rate} '
                              f'time:{formatted_time} '
                              f'send_num:{patient_data.send_num}')
        
    def qos_mode_change(self, reliab_num):
        if self.cur_mode == reliab_num:
            return
        if self.publisher_ is not None:
            self.destroy_publisher(self.publisher_)
            self.get_logger().info('Destroyed old publisher')
        self.cur_mode = reliab_num
        if reliab_num == 0:
            qos = QoSProfile( reliability=QoSReliabilityPolicy.BEST_EFFORT, \
                durability=QoSDurabilityPolicy.VOLATILE, depth=10 ) 
            self.publisher_ = self.create_publisher(PatientData, f'monitor{self.patient_id}/ecg', qos)
        elif reliab_num == 1:
            qos = QoSProfile( reliability=QoSReliabilityPolicy.RELIABLE, \
		        durability=DurabilityPolicy.TRANSIENT_LOCAL, depth=1 ) 
            self.publisher_ = self.create_publisher(PatientData, f'monitor{self.patient_id}/ecg', qos)
        else:
            self.publisher_ = self.create_publisher(PatientData, f'monitor{self.patient_id}/ecg', 10)
        
    def param_callback(self, params):
        for param in params:
            if param.name == 'patient_id':
                self.patient_id = param.value
                self.get_logger().info(f'Updated patient_id: {param.value}')
            elif param.name == 're_mode':
                self.qos_mode_change(param.value)
                self.get_logger().info(f'Updated re_mode: {param.value}')
                
        return SetParametersResult(successful=True)


def main(args=None):
    rclpy.init(args=args)
    monitor = Monitor()
    rclpy.spin(monitor)
    monitor.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()