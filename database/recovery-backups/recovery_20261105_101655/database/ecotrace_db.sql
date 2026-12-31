-- Read-only logical backup; server Dalvi:3306 10.4.32-MariaDB
CREATE DATABASE IF NOT EXISTS `ecotrace_db` CHARACTER SET utf8mb4;
USE `ecotrace_db`;
SET FOREIGN_KEY_CHECKS=0;

-- Table alembic_version
DROP TABLE IF EXISTS `ecotrace_db`.`alembic_version`;
CREATE TABLE `alembic_version` (
  `version_num` varchar(32) NOT NULL,
  PRIMARY KEY (`version_num`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
INSERT INTO `ecotrace_db`.`alembic_version` (`version_num`) VALUES ('20261104_02');

SET FOREIGN_KEY_CHECKS=1;
