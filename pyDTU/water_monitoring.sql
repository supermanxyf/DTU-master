-- 创建数据库
CREATE DATABASE IF NOT EXISTS water_monitoring;
USE water_monitoring;
-- 1. 用户表 (users)
CREATE TABLE users (
                       id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
                       username VARCHAR(50) NOT NULL COMMENT '用户名',
                       password VARCHAR(255) NOT NULL COMMENT '密码 (加密存储)',
                       real_name VARCHAR(50) COMMENT '真实姓名',
                       email VARCHAR(100) COMMENT '邮箱',
                       phone VARCHAR(20) COMMENT '手机号码',
                       role ENUM('ADMIN', 'OPERATOR', 'VIEWER') DEFAULT 'VIEWER' COMMENT '角色：管理员/操作员/查看者',
                       created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                       updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                       UNIQUE KEY uk_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='精简版用户表';

-- 2. 设备信息表 (device_info)
CREATE TABLE device_info (
                             id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
                             device_code VARCHAR(50) NOT NULL COMMENT '设备编号 (唯一)',
                             device_name VARCHAR(100) NOT NULL COMMENT '设备名称',
                             device_description VARCHAR(200) COMMENT '设备描述',
                             device_type ENUM('WATER', 'PRESSURE') NOT NULL COMMENT '设备类型：WATER=水表，PRESSURE=水压',
                             status ENUM('ONLINE', 'OFFLINE') DEFAULT 'OFFLINE' COMMENT '设备状态',
                             current_reading DECIMAL(10,3) DEFAULT 0.000 COMMENT '当前读数',
                             cumulative_usage DECIMAL(10,2) DEFAULT 0.00 COMMENT '累计用水量',
                             unit VARCHAR(10) DEFAULT 'm³' COMMENT '计量单位',
                             installation_location VARCHAR(100) COMMENT '安装位置',
                             initial_reading DECIMAL(10,2) DEFAULT 0.00 COMMENT '初始安装读数',
                             owner_id INT COMMENT '设备负责人 ID',
                             created_by INT COMMENT '创建人 ID',
                             updated_by INT COMMENT '更新人 ID',
                             created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                             updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                             UNIQUE KEY uk_device_code (device_code),
                             INDEX idx_device_type (device_type),
                             INDEX idx_status (status),
                             FOREIGN KEY (owner_id) REFERENCES users (id) ON DELETE SET NULL,
                             FOREIGN KEY (created_by) REFERENCES users (id) ON DELETE SET NULL,
                             FOREIGN KEY (updated_by) REFERENCES users (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='设备信息表';

-- 3. 用户设备关联表 (user_device_relation)
CREATE TABLE user_device_relation (
                                      id INT AUTO_INCREMENT PRIMARY KEY COMMENT '关联 ID',
                                      user_id INT NOT NULL COMMENT '用户 ID',
                                      device_code VARCHAR(50) NOT NULL COMMENT '设备编号',
                                      permission_type ENUM('READ', 'WRITE', 'ADMIN') DEFAULT 'READ' COMMENT '权限类型：READ=只读，WRITE=读写，ADMIN=管理',
                                      assigned_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '分配时间',
                                      assigned_by INT COMMENT '分配人 ID',
                                      created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                                      UNIQUE KEY uk_user_device (user_id, device_code),
                                      INDEX idx_user_id (user_id),
                                      INDEX idx_device_code (device_code),
                                      FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                                      FOREIGN KEY (device_code) REFERENCES device_info (device_code) ON DELETE CASCADE,
                                      FOREIGN KEY (assigned_by) REFERENCES users (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户设备权限关联表';

-- 4. 设备连接配置表 (device_connection)
CREATE TABLE device_connection (
                                   id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
                                   device_code VARCHAR(50) NOT NULL COMMENT '设备编号 (唯一)',
                                   baud_rate INT DEFAULT 9600 COMMENT '波特率',
                                   data_bits TINYINT DEFAULT 8 COMMENT '数据位',
                                   stop_bits TINYINT DEFAULT 1 COMMENT '停止位',
                                   parity CHAR(1) DEFAULT 'N' COMMENT '校验位：N=无，E=偶，O=奇',
                                   protocol_type VARCHAR(20) DEFAULT 'MODBUS' COMMENT '协议类型',
                                   ip_address VARCHAR(20) COMMENT 'IP 地址',
                                   port INT COMMENT '端口号',
                                   sim_card_number VARCHAR(20) COMMENT 'SIM 卡号',
                                   created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                   updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                                   UNIQUE KEY uk_device_code (device_code),
                                   FOREIGN KEY (device_code) REFERENCES device_info (device_code) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='设备连接配置表';

-- 5. 原始数据表 (raw_data)
CREATE TABLE raw_data (
                          id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
                          device_code VARCHAR(50) NOT NULL COMMENT '设备编号',
                          raw_value DECIMAL(10,3) NOT NULL COMMENT '设备原始值，保留三位小数',
                          collect_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '采集时间',
                          created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
                          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
                          INDEX idx_device_time (device_code, collect_time) COMMENT '设备和时间索引',
                          FOREIGN KEY (device_code) REFERENCES device_info (device_code) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='原始数据表';

-- 6. 每日统计数据表 (daily_stats)
CREATE TABLE daily_stats (
                             id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
                             device_code VARCHAR(50) NOT NULL COMMENT '设备编号',
                             stat_date DATE NOT NULL COMMENT '统计日期',
                             `usage` DECIMAL(10,3) NOT NULL COMMENT '当日用水量',
                             start_reading DECIMAL(10,3) NOT NULL COMMENT '起始读数',
                             end_reading DECIMAL(10,3) NOT NULL COMMENT '结束读数',
                             max_flow_rate DECIMAL(8,3) COMMENT '最大流量 (m³/h)',
                             min_flow_rate DECIMAL(8,3) COMMENT '最小流量 (m³/h)',
                             usage_duration INT COMMENT '用水时长 (分钟)',
                             created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                             updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                             UNIQUE KEY uk_device_date (device_code, stat_date) COMMENT '设备和日期唯一键',
                             INDEX idx_stat_date (stat_date) COMMENT '统计日期索引',
                             FOREIGN KEY (device_code) REFERENCES device_info (device_code) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='每日统计数据表';

-- 7. 月度统计数据表 (monthly_stats)
CREATE TABLE monthly_stats (
                               id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
                               device_code VARCHAR(50) NOT NULL COMMENT '设备编号',
                               stat_month VARCHAR(7) NOT NULL COMMENT '统计月份，格式为 YYYY-MM',
                               monthly_usage DECIMAL(10,3) NOT NULL COMMENT '当月用水量',
                               created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                               updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                               UNIQUE KEY uk_device_month (device_code, stat_month) COMMENT '设备和月份唯一键',
                               INDEX idx_stat_month (stat_month) COMMENT '统计月份索引',
                               FOREIGN KEY (device_code) REFERENCES device_info (device_code) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='月度统计数据表';

-- 8. 系统配置表 (system_config)
CREATE TABLE system_config (
                               id INT AUTO_INCREMENT PRIMARY KEY COMMENT '配置 ID',
                               config_type ENUM('BASIC', 'DATABASE', 'COMMUNICATION') NOT NULL COMMENT '配置类型：BASIC=基础配置，DATABASE=数据库配置，COMMUNICATION=通信配置',
                               config_key VARCHAR(100) NOT NULL COMMENT '配置键',
                               config_value TEXT COMMENT '配置值',
                               config_description VARCHAR(200) COMMENT '配置描述',
                               is_encrypted BOOLEAN DEFAULT FALSE COMMENT '是否加密存储',
                               created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                               updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                               UNIQUE KEY uk_type_key (config_type, config_key),
                               INDEX idx_config_type (config_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';

-- 9. 配置文件生成记录表 (config_file_records)
CREATE TABLE config_file_records (
                                     id INT AUTO_INCREMENT PRIMARY KEY COMMENT '记录 ID',
                                     file_name VARCHAR(100) NOT NULL COMMENT '文件名，如 database_config.json',
                                     file_type ENUM('JSON', 'YAML', 'INI', 'XML') NOT NULL COMMENT '文件类型',
                                     file_content LONGTEXT COMMENT '文件内容',
                                     file_path VARCHAR(255) COMMENT '文件存储路径',
                                     file_size INT COMMENT '文件大小 (字节)',
                                     generated_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '生成时间',
                                     generated_by INT COMMENT '生成用户 ID',
                                     is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
                                     created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                     updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                                     INDEX idx_file_type (file_type),
                                     INDEX idx_generated_at (generated_at),
                                     FOREIGN KEY (generated_by) REFERENCES users (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='配置文件生成记录表';

-- 10. 应用模块配置关联表 (app_module_config)
CREATE TABLE app_module_config (
                                   id INT AUTO_INCREMENT PRIMARY KEY COMMENT '关联 ID',
                                   module_name VARCHAR(100) NOT NULL COMMENT '模块名称',
                                   module_description VARCHAR(200) COMMENT '模块描述',
                                   config_file_id INT COMMENT '关联配置文件 ID',
                                   priority INT DEFAULT 0 COMMENT '优先级 (数字越小优先级越高)',
                                   is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
                                   created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                   updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                                   UNIQUE KEY uk_module_name (module_name),
                                   INDEX idx_priority (priority),
                                   FOREIGN KEY (config_file_id) REFERENCES config_file_records (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='应用模块配置关联表';


-- ==================== 数据插入 ====================
-- 用户表示例数据
INSERT INTO users (username, password, real_name, email, role, created_at, updated_at) VALUES
    ('admin', 'password123', '系统管理员', 'admin@example.com', 'ADMIN', '2025-01-15 00:00:00', '2025-01-15 00:00:00'),
    ('zs', 'password123', '张操作员', 'operator1@example.com', 'OPERATOR', '2025-01-15 00:30:00', '2025-01-15 00:30:00'),
    ('ls', 'password123', '李观察员', 'viewer1@example.com', 'VIEWER', '2025-01-15 01:00:00', '2025-01-15 01:00:00');

-- 设备信息表示例数据
INSERT INTO device_info (
    device_code, device_name, device_description, device_type, status,
    current_reading, cumulative_usage, installation_location, initial_reading,
    owner_id, created_by, created_at, updated_at
) VALUES
      ('W001', '1号楼水表', '1号楼总进水表', 'WATER', 'ONLINE',
       1234.567, 2345.67, '1号楼地下室', 1000.00, 1, 1, '2025-01-15 02:00:00', '2025-01-15 02:00:00'),
      ('W002', '2号楼水表', '2号楼总进水表', 'WATER', 'ONLINE',
       2345.678, 3456.78, '2号楼设备间', 2000.00, 2, 1, '2025-01-15 02:10:00', '2025-01-15 02:10:00'),
      ('P001', '1号楼水压', '1号楼顶层水压监测', 'PRESSURE', 'ONLINE',
       0.450, 0.00, '1号楼天台', 0.00, 1, 1, '2025-01-15 02:20:00', '2025-01-15 02:20:00'),
      ('P002', '2号楼水压', '2号楼顶层水压监测', 'PRESSURE', 'OFFLINE',
       0.480, 0.00, '2号楼天台', 0.00, 2, 1, '2025-01-15 02:30:00', '2025-01-15 02:30:00');

-- 用户设备关联表示例数据
INSERT INTO user_device_relation (user_id, device_code, permission_type, assigned_by, created_at, updated_at) VALUES
    (1, 'W001', 'ADMIN', 1, '2025-01-15 03:00:00', '2025-01-15 03:00:00'),
    (1, 'W002', 'ADMIN', 1, '2025-01-15 03:05:00', '2025-01-15 03:05:00'),
    (1, 'P001', 'ADMIN', 1, '2025-01-15 03:10:00', '2025-01-15 03:10:00'),
    (2, 'W001', 'WRITE', 1, '2025-01-15 03:15:00', '2025-01-15 03:15:00'),
    (2, 'W002', 'WRITE', 1, '2025-01-15 03:20:00', '2025-01-15 03:20:00'),
    (3, 'W001', 'READ', 2, '2025-01-15 03:25:00', '2025-01-15 03:25:00');

-- 设备连接配置表示例数据
INSERT INTO device_connection (
    device_code, baud_rate, data_bits, stop_bits, parity,
    protocol_type, ip_address, port, sim_card_number, created_at, updated_at
) VALUES
      ('W001', 9600, 8, 1, 'N', 'MODBUS', '192.168.1.101', 502, '1234567890', '2025-01-15 04:00:00', '2025-01-15 04:00:00'),
      ('W002', 9600, 8, 1, 'N', 'MODBUS', '192.168.1.102', 502, '1234567890', '2025-01-15 04:05:00', '2025-01-15 04:05:00'),
      ('P001', 4800, 7, 2, 'E', 'DLT645', NULL, NULL, '1234567890', '2025-01-15 04:10:00', '2025-01-15 04:10:00'),
      ('P002', 4800, 7, 2, 'E', 'DLT645', NULL, NULL, '1234567890', '2025-01-15 04:15:00', '2025-01-15 04:15:00');

-- 原始数据表示例数据
INSERT INTO raw_data (device_code, raw_value, collect_time, created_at, updated_at) VALUES
    ('W001', 1234.567, '2025-01-15 08:00:00', '2025-01-15 08:00:01', '2025-01-15 08:00:01'),
    ('W002', 2345.678, '2025-01-15 08:00:00', '2025-01-15 08:00:01', '2025-01-15 08:00:01'),
    ('P001', 0.450, '2025-01-15 08:00:00', '2025-01-15 08:00:01', '2025-01-15 08:00:01'),
    ('P002', 0.480, '2025-01-15 08:00:00', '2025-01-15 08:00:01', '2025-01-15 08:00:01');

-- 每日统计数据表示例数据
INSERT INTO daily_stats (device_code, stat_date, `usage`, start_reading, end_reading,
                         max_flow_rate, min_flow_rate, usage_duration, created_at, updated_at
) VALUES
      ('W001', '2025-01-15', 12.500, 1222.067, 1234.567, 0.850, 0.120, 480, '2025-01-15 20:00:00', '2025-01-15 20:00:00'),
      ('W002', '2025-01-15', 15.300, 2330.378, 2345.678, 0.920, 0.150, 520, '2025-01-15 20:00:00', '2025-01-15 20:00:00');

-- 月度统计数据表示例数据
INSERT INTO monthly_stats (device_code, stat_month, monthly_usage, created_at, updated_at) VALUES
    ('W001', '2025-01', 234.567, '2025-01-15 23:00:00', '2025-01-15 23:00:00'),
    ('W002', '2025-01', 345.678, '2025-01-15 23:00:00', '2025-01-15 23:00:00'),
    ('P001', '2025-01', 0.000, '2025-01-15 23:00:00', '2025-01-15 23:00:00'),
    ('P002', '2025-01', 0.000, '2025-01-15 23:00:00', '2025-01-15 23:00:00');

-- 系统配置数据
INSERT INTO system_config (config_type, config_key, config_value, config_description, is_encrypted, created_at, updated_at) VALUES
    ('BASIC', 'app_name', 'DTU 管理系统', '应用名称', FALSE, '2025-01-15 09:00:00', '2025-01-15 09:00:00'),
    ('BASIC', 'app_version', '2.0.0', '应用版本', FALSE, '2025-01-15 09:00:00', '2025-01-15 09:00:00'),
    ('BASIC', 'run_environment', '生产环境', '运行环境', FALSE, '2025-01-15 09:00:00', '2025-01-15 09:00:00'),
    ('BASIC', 'server_port', '8080', '服务端口', FALSE, '2025-01-15 09:00:00', '2025-01-15 09:00:00'),
    ('BASIC', 'max_connections', '200', '最大连接数', FALSE, '2025-01-15 09:00:00', '2025-01-15 09:00:00'),
    ('BASIC', 'timezone', 'UTC+8', '时区设置', FALSE, '2025-01-15 09:00:00', '2025-01-15 09:00:00'),
    ('DATABASE', 'db_host', 'localhost', '数据库主机', FALSE, '2025-01-15 09:10:00', '2025-01-15 09:10:00'),
    ('DATABASE', 'db_port', '3306', '数据库端口', FALSE, '2025-01-15 09:10:00', '2025-01-15 09:10:00'),
    ('DATABASE', 'db_name', 'water_monitoring', '数据库名称', FALSE, '2025-01-15 09:10:00', '2025-01-15 09:10:00'),
    ('DATABASE', 'db_username', 'root', '数据库用户名', FALSE, '2025-01-15 09:10:00', '2025-01-15 09:10:00'),
    ('DATABASE', 'db_password', 'encrypted_password_here', '数据库密码', TRUE, '2025-01-15 09:10:00', '2025-01-15 09:10:00'),
    ('DATABASE', 'connection_pool_size', '20', '连接池大小', FALSE, '2025-01-15 09:10:00', '2025-01-15 09:10:00'),
    ('COMMUNICATION', 'serial_device', '/dev/ttyUSB0', '串口设备', FALSE, '2025-01-15 09:20:00', '2025-01-15 09:20:00'),
    ('COMMUNICATION', 'baud_rate', '9600', '波特率', FALSE, '2025-01-15 09:20:00', '2025-01-15 09:20:00'),
    ('COMMUNICATION', 'data_bits', '8', '数据位', FALSE, '2025-01-15 09:20:00', '2025-01-15 09:20:00'),
    ('COMMUNICATION', 'stop_bits', '1', '停止位', FALSE, '2025-01-15 09:20:00', '2025-01-15 09:20:00'),
    ('COMMUNICATION', 'parity', 'N', '校验位', FALSE, '2025-01-15 09:20:00', '2025-01-15 09:20:00'),
    ('COMMUNICATION', 'timeout', '30', '通信超时 (秒)', FALSE, '2025-01-15 09:20:00', '2025-01-15 09:20:00');

-- 配置文件生成记录
INSERT INTO config_file_records (
    file_name, file_type, file_content, file_path, file_size, generated_by, is_active,
    created_at, updated_at
) VALUES (
             'app_config_20230615.json',
             'JSON',
             '{"BASIC": {"app_name":"DTU 管理系统","app_version":"2.0.0","run_environment":"生产环境","server_port":"8080","max_connections":"200","timezone":"UTC+8"},"DATABASE": {"db_host":"localhost","db_port":"3306","db_name":"water_monitoring","db_username":"root","db_password":"*****","connection_pool_size":"20"},"COMMUNICATION": {"serial_device":"/dev/ttyUSB0","baud_rate":"9600","data_bits":"8","stop_bits":"1","parity":"N","timeout":"30"}}',
             '/etc/app/config/',
             1024,
             1,
             TRUE,
             '2025-01-15 10:00:00',
             '2025-01-15 10:00:00'
         );

-- 应用模块配置关联
INSERT INTO app_module_config (
    module_name, module_description, config_file_id, priority, is_active,
    created_at, updated_at
) VALUES (
             '核心通信模块',
             '负责设备数据采集和指令下发',
             1,
             1,
             TRUE,
             '2025-01-15 11:00:00',
             '2025-01-15 11:00:00'
         ),
         (
             '数据存储模块',
             '处理数据持久化和查询',
             1,
             2,
             TRUE,
             '2025-01-15 11:05:00',
             '2025-01-15 11:05:00'
         ),
         (
             '报表生成模块',
             '生成用水量统计报表',
             NULL,
             3,
             FALSE,
             '2025-01-15 11:10:00',
             '2025-01-15 11:10:00'
         );