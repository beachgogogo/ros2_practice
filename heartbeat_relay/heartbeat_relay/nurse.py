import rclpy
from rclpy.node import Node
from patient_interface.msg import PatientData
from datetime import datetime
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy

class Nurse(Node):
    def __init__(self):
        super().__init__('nurse')
        self.subscription = []
        # 获取参数
        self.declare_parameter('nurse_id', 0)
        self.declare_parameter('monitor_num',0)
        self.nurse_id = self.get_parameter('nurse_id').value
        self.monitor_num = self.get_parameter('monitor_num').value
        self.rec_num = [0, 0]
        # self.get_logger().info(f'self.monitor_num ：{self.monitor_num} {type(self.monitor_num)}')
        qos_sensor = QoSProfile( reliability=QoSReliabilityPolicy.BEST_EFFORT, \
		    durability=QoSDurabilityPolicy.VOLATILE, depth=10 ) 
        for i in range(0, self.monitor_num):
            self.subscription.append(self.create_subscription(
                PatientData,
                f'monitor{i+1}/ecg',
                self.listener_callback,
                qos_sensor))
            self.subscription[i]  # prevent unused variable warning
        self.get_logger().info('护士节点已启动，正在监听患者心电图数据...')

    def listener_callback(self, patient_data):
        sec = patient_data.timestamp.sec
        nanosec = patient_data.timestamp.nanosec
        dt = datetime.fromtimestamp(sec + nanosec/1e9)
        formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
        patient_data_str = f'{patient_data.patient_id} heart_rate:{patient_data.heart_rate} {formatted_time}'
        self.rec_num[patient_data.patient_id-1] = self.rec_num[patient_data.patient_id-1] + 1
        if patient_data.patient_id == 1:
            loss = round(self.rec_num[0] / patient_data.send_num * 100,2)
        else:
            loss = round(self.rec_num[1] / patient_data.send_num * 100,2)
        if 40 <= patient_data.heart_rate <= 120:
            self.get_logger().info(f'nurse{self.nurse_id}: safe! {patient_data_str} loss_rate{patient_data.patient_id}:{loss}%')
        else:
            self.get_logger().info(f'nurse{self.nurse_id}: warning! {patient_data_str} loss_rate{patient_data.patient_id}:{loss}%')

    # def check_publishers(self):
    #     # 查询publisher数量
    #     pub_count = self.count_publishers('chatter')
        

def main(args=None):
    rclpy.init(args=args)
    nurse = Nurse()
    rclpy.spin(nurse)
    nurse.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()