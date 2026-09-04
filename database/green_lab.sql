-- SQL Schema for Green Computer Lab Power Usage Analysis System
-- Database: green_lab

CREATE DATABASE IF NOT EXISTS `green_lab` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `green_lab`;

-- 1. Table: users
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(100) NOT NULL,
  `email` VARCHAR(100) NOT NULL UNIQUE,
  `password` VARCHAR(255) NOT NULL,
  `role` ENUM('admin', 'lab_assistant', 'student') NOT NULL DEFAULT 'student',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Password for demo accounts is 'password123' (hashed)
INSERT INTO `users` (`id`, `name`, `email`, `password`, `role`) VALUES
(1, 'System Administrator', 'admin@ewu.edu.bd', '$2y$10$4.aJbXlQnI8S0yQn8BwV.eM1.qg00W/o7mB4kI8uE9F1Zg2K3L4Ma', 'admin'),
(2, 'Lab Assistant John', 'assistant@ewu.edu.bd', '$2y$10$4.aJbXlQnI8S0yQn8BwV.eM1.qg00W/o7mB4kI8uE9F1Zg2K3L4Ma', 'lab_assistant'),
(3, 'Student Observer', 'student@ewu.edu.bd', '$2y$10$4.aJbXlQnI8S0yQn8BwV.eM1.qg00W/o7mB4kI8uE9F1Zg2K3L4Ma', 'student');

-- 2. Table: computers
DROP TABLE IF EXISTS `computers`;
CREATE TABLE `computers` (
  `computer_id` INT AUTO_INCREMENT PRIMARY KEY,
  `computer_name` VARCHAR(50) NOT NULL,
  `lab_number` VARCHAR(20) NOT NULL,
  `power_rating` INT NOT NULL DEFAULT 180, -- Watts (active power)
  `status` ENUM('active', 'idle', 'sleep', 'shutdown') NOT NULL DEFAULT 'active',
  `location` VARCHAR(100) DEFAULT 'Main Computer Center',
  `last_updated` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Seed 50 Computers (Lab A: PC1-20, Lab B: PC21-35, Lab C: PC36-50)
DELIMITER //
CREATE PROCEDURE SeedComputers()
BEGIN
  DECLARE i INT DEFAULT 1;
  DECLARE lab VARCHAR(20);
  DECLARE init_status VARCHAR(20);
  
  WHILE i <= 50 DO
    IF i <= 20 THEN SET lab = 'Lab A';
    ELSEIF i <= 35 THEN SET lab = 'Lab B';
    ELSE SET lab = 'Lab C';
    END IF;
    
    IF i % 4 = 1 THEN SET init_status = 'active';
    ELSEIF i % 4 = 2 THEN SET init_status = 'idle';
    ELSEIF i % 4 = 3 THEN SET init_status = 'sleep';
    ELSE SET init_status = 'shutdown';
    END IF;

    INSERT INTO `computers` (`computer_id`, `computer_name`, `lab_number`, `power_rating`, `status`, `location`)
    VALUES (i, CONCAT('PC-', i), lab, 180, init_status, CONCAT(lab, ' Row ', CEIL(i/5)));
    
    SET i = i + 1;
  END WHILE;
END //
DELIMITER ;

CALL SeedComputers();
DROP PROCEDURE SeedComputers;

-- 3. Table: energy_logs
DROP TABLE IF EXISTS `energy_logs`;
CREATE TABLE `energy_logs` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `computer_id` INT NOT NULL,
  `state` ENUM('active', 'idle', 'sleep', 'shutdown') NOT NULL,
  `power` DECIMAL(8,2) NOT NULL, -- Watts
  `energy` DECIMAL(10,4) NOT NULL, -- kWh
  `cost` DECIMAL(10,2) NOT NULL, -- BDT
  `co2` DECIMAL(10,4) NOT NULL, -- kg CO2
  `log_date` DATE NOT NULL,
  `log_time` TIME NOT NULL,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`computer_id`) REFERENCES `computers`(`computer_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Table: idle_logs
DROP TABLE IF EXISTS `idle_logs`;
CREATE TABLE `idle_logs` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `computer_id` INT NOT NULL,
  `idle_minutes` INT NOT NULL,
  `detected_time` DATETIME NOT NULL,
  `policy_applied` VARCHAR(100) DEFAULT 'None',
  FOREIGN KEY (`computer_id`) REFERENCES `computers`(`computer_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Table: recommendations
DROP TABLE IF EXISTS `recommendations`;
CREATE TABLE `recommendations` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `computer_id` INT DEFAULT NULL,
  `recommendation` TEXT NOT NULL,
  `expected_saving` DECIMAL(10,2) NOT NULL, -- BDT/Month
  `generated_time` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO `recommendations` (`computer_id`, `recommendation`, `expected_saving`, `generated_time`) VALUES
(5, 'Enforce Sleep policy after 20 minutes of inactivity during off-peak hours.', 1450.00, NOW()),
(12, 'Shutdown PC automatically at 09:00 PM on weekdays.', 2300.00, NOW()),
(28, 'Enable Weekend Mode policy for Lab B to prevent overnight idling.', 4800.00, NOW()),
(42, 'Upgrade power management BIOS settings to low-power ACPI sleep state.', 1100.00, NOW());

-- 6. Table: simulation_history
DROP TABLE IF EXISTS `simulation_history`;
CREATE TABLE `simulation_history` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `simulation_date` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  `before_energy` DECIMAL(10,2) NOT NULL,
  `after_energy` DECIMAL(10,2) NOT NULL,
  `saving` DECIMAL(10,2) NOT NULL,
  `co2_before` DECIMAL(10,2) NOT NULL,
  `co2_after` DECIMAL(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO `simulation_history` (`simulation_date`, `before_energy`, `after_energy`, `saving`, `co2_before`, `co2_after`) VALUES
(NOW() - INTERVAL 5 DAY, 63.30, 50.70, 19.91, 34.80, 27.88),
(NOW() - INTERVAL 4 DAY, 65.10, 51.20, 21.35, 35.80, 28.16),
(NOW() - INTERVAL 3 DAY, 61.80, 48.90, 20.87, 33.99, 26.89),
(NOW() - INTERVAL 2 DAY, 64.00, 50.10, 21.72, 35.20, 27.55),
(NOW() - INTERVAL 1 DAY, 62.50, 49.50, 20.80, 34.37, 27.22);

-- 7. Table: admin_settings
DROP TABLE IF EXISTS `admin_settings`;
CREATE TABLE `admin_settings` (
  `id` INT PRIMARY KEY DEFAULT 1,
  `electricity_rate` DECIMAL(8,2) NOT NULL DEFAULT 12.00, -- BDT per kWh
  `emission_factor` DECIMAL(8,4) NOT NULL DEFAULT 0.5500, -- kg CO2 per kWh
  `sleep_timeout` INT NOT NULL DEFAULT 20, -- minutes
  `shutdown_timeout` INT NOT NULL DEFAULT 90, -- minutes
  `active_power_rating` INT NOT NULL DEFAULT 180, -- Watts
  `idle_power_rating` INT NOT NULL DEFAULT 95, -- Watts
  `sleep_power_rating` INT NOT NULL DEFAULT 10, -- Watts
  `shutdown_power_rating` INT NOT NULL DEFAULT 0, -- Watts
  `active_policy` VARCHAR(50) DEFAULT 'Sleep After 20 Minutes'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO `admin_settings` (`id`, `electricity_rate`, `emission_factor`, `sleep_timeout`, `shutdown_timeout`, `active_policy`) 
VALUES (1, 12.00, 0.5500, 20, 90, 'Sleep After 20 Minutes')
ON DUPLICATE KEY UPDATE `electricity_rate` = 12.00;
