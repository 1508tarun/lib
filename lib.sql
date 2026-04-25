-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1:3306
-- Generation Time: Mar 23, 2024 at 06:14 AM
-- Server version: 8.2.0
-- PHP Version: 8.2.13

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `department library`
--

-- --------------------------------------------------------

--
-- Table structure for table `belongs`
--

DROP TABLE IF EXISTS `belongs`;
CREATE TABLE IF NOT EXISTS `belongs` (
  `ISBN` int NOT NULL,
  `CID` int NOT NULL,
  PRIMARY KEY (`ISBN`,`CID`),
  KEY `CID` (`CID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `book`
--

DROP TABLE IF EXISTS `book`;
CREATE TABLE IF NOT EXISTS `book` (
  `ISBN` int NOT NULL,
  `TITTLE` text NOT NULL,
  `AUTHOR` text NOT NULL,
  `PRICE` int NOT NULL,
  `NO_OF_COPIES` int NOT NULL,
  `PID` int DEFAULT NULL,
  PRIMARY KEY (`ISBN`),
  KEY `PID` (`PID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `book`
--

INSERT INTO `book` (`ISBN`, `TITTLE`, `AUTHOR`, `PRICE`, `NO_OF_COPIES`, `PID`) VALUES
(1, 'Data Structures in C', 'Chethan', 299, 24, 101),
(2, 'Python Programming', 'Madhan', 499, 56, 103),
(3, 'DBMS', 'Syed', 349, 15, 105),
(4, 'ATCD', 'Ranjan', 699, 65, 104),
(121, 'DBMS', 'Syed', 2121, 15, 101),
(567, 'AWS DISCOVERY DAY', 'Amazon', 567, 1, 102);

--
-- Triggers `book`
--
DROP TRIGGER IF EXISTS `BT`;
DELIMITER $$
CREATE TRIGGER `BT` BEFORE INSERT ON `book` FOR EACH ROW IF NEW.no_of_copies <0 THEN
  SIGNAL SQLSTATE '02000' SET MESSAGE_TEXT='BOOK COPIES CANNOT BE NEGATIVE';
END IF
$$
DELIMITER ;
DROP TRIGGER IF EXISTS `BT2`;
DELIMITER $$
CREATE TRIGGER `BT2` BEFORE UPDATE ON `book` FOR EACH ROW IF NEW.no_of_copies <0 THEN
  SIGNAL SQLSTATE '02000' SET MESSAGE_TEXT='BOOK COPIES CANNOT BE NEGATIVE';
END IF
$$
DELIMITER ;

-- --------------------------------------------------------

--
-- Table structure for table `course`
--

DROP TABLE IF EXISTS `course`;
CREATE TABLE IF NOT EXISTS `course` (
  `CID` int NOT NULL,
  `CNAME` text NOT NULL,
  `SEM` int NOT NULL,
  PRIMARY KEY (`CID`),
  UNIQUE KEY `SEM` (`SEM`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `lending`
--

DROP TABLE IF EXISTS `lending`;
CREATE TABLE IF NOT EXISTS `lending` (
  `DATE_DUE` date NOT NULL,
  `DATE_OUT` date NOT NULL,
  `RETURN_DATE` date NOT NULL,
  `ISBN` int NOT NULL,
  `USN` varchar(15) NOT NULL,
  `TITTLE` text NOT NULL,
  PRIMARY KEY (`ISBN`,`USN`),
  KEY `USN` (`USN`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `lending`
--

INSERT INTO `lending` (`DATE_DUE`, `DATE_OUT`, `RETURN_DATE`, `ISBN`, `USN`, `TITTLE`) VALUES
('0000-00-00', '2024-03-17', '2024-03-18', 1, '4JN21AI028', ''),
('0000-00-00', '2024-03-16', '2024-03-18', 1, '4JN21AI052', ''),
('2024-04-01', '2024-03-22', '0000-00-00', 1, '4JN21AI056', ''),
('2024-03-28', '2024-03-18', '0000-00-00', 2, '4JN21AI028', ''),
('0000-00-00', '2024-03-18', '2024-03-18', 2, '4JN21AI055', ''),
('2024-03-06', '2024-02-25', '0000-00-00', 123, '4JN21AI029', ''),
('2024-03-24', '2024-03-14', '0000-00-00', 566, '4JN21AI0551', ''),
('2024-03-28', '2024-03-18', '0000-00-00', 567, '4JN21AI029', ''),
('0000-00-00', '2024-03-16', '2024-03-22', 567, '4JN21AI052', ''),
('2024-03-27', '2024-03-17', '0000-00-00', 567, '4JN21CS083', '');

-- --------------------------------------------------------

--
-- Table structure for table `publisher`
--

DROP TABLE IF EXISTS `publisher`;
CREATE TABLE IF NOT EXISTS `publisher` (
  `PID` int NOT NULL,
  `PNAME` text NOT NULL,
  PRIMARY KEY (`PID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `publisher`
--

INSERT INTO `publisher` (`PID`, `PNAME`) VALUES
(101, 'NAVEEN'),
(102, 'BHAT'),
(103, 'PRANAV'),
(104, 'MANOJ'),
(105, 'NIKHIL'),
(106, 'TARUN'),
(321, 'sdf');

-- --------------------------------------------------------

--
-- Table structure for table `student`
--

DROP TABLE IF EXISTS `student`;
CREATE TABLE IF NOT EXISTS `student` (
  `USN` varchar(15) NOT NULL,
  `NAME` text NOT NULL,
  `EMAIL` varchar(40) NOT NULL,
  `SEM` int NOT NULL,
  `PASSWORD` varchar(100) NOT NULL,
  PRIMARY KEY (`USN`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `student`
--

INSERT INTO `student` (`USN`, `NAME`, `EMAIL`, `SEM`, `PASSWORD`) VALUES
('4JN21AI010', 'ARQAM ZAKRIYA', 'AZK@gmail.com', 6, '1f32aa4c9a1d2ea010adcf2348166a04'),
('4JN21AI0228', 'PRAVEEN', 'praveen@gmail.com', 5, '827ccb0eea8a706c4c34a16891f84e7b'),
('4JN21AI028', 'PRAVEEN', 'praveen@gmail.com', 5, '827ccb0eea8a706c4c34a16891f84e7b'),
('4JN21AI029', 'NAVNEETH', 'NAV@GMAIL.COM', 5, '827ccb0eea8a706c4c34a16891f84e7b'),
('4JN21AI052', 'SUMAN K S', 'sumanks136@gmail.com', 5, '827ccb0eea8a706c4c34a16891f84e7b'),
('4JN21AI055', 'TARUN K HILLODI', 'tarunhillodi2003@gmail.com', 5, '827ccb0eea8a706c4c34a16891f84e7b'),
('4JN21AI056', 'TEJAS D N', 'tejas@gmail.com', 5, '81dc9bdb52d04dc20036dbd8313ed055'),
('4JN21CS083', 'MANOJ C P ', 'manoj@gmail.com', 5, '827ccb0eea8a706c4c34a16891f84e7b');
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
