-- MySQL dump 10.13  Distrib 8.0.45, for Win64 (x86_64)
--
-- Host: localhost    Database: smart_city_waste_management
-- ------------------------------------------------------
-- Server version	8.0.45

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `cell`
--

DROP TABLE IF EXISTS `cell`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cell` (
  `Cell_ID` int NOT NULL AUTO_INCREMENT,
  `Sector_ID` int NOT NULL,
  `C_NAME` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`Cell_ID`),
  KEY `Sector_ID` (`Sector_ID`),
  CONSTRAINT `cell_ibfk_1` FOREIGN KEY (`Sector_ID`) REFERENCES `sector` (`Sector_ID`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `collectiontruck`
--

DROP TABLE IF EXISTS `collectiontruck`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `collectiontruck` (
  `Truck_ID` int NOT NULL AUTO_INCREMENT,
  `Plate_Number` varchar(20) DEFAULT NULL,
  `Driver_Name` varchar(100) DEFAULT NULL,
  `Capacity` decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (`Truck_ID`),
  UNIQUE KEY `Plate_Number` (`Plate_Number`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `district`
--

DROP TABLE IF EXISTS `district`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `district` (
  `District_ID` int NOT NULL AUTO_INCREMENT,
  `D_NAME` enum('NYARUGENGE','KICUKIRO','GASABO') NOT NULL,
  PRIMARY KEY (`District_ID`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `household`
--

DROP TABLE IF EXISTS `household`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `household` (
  `Household_ID` int NOT NULL AUTO_INCREMENT,
  `Cell_ID` int NOT NULL,
  `Resident_Name` varchar(100) DEFAULT NULL,
  `Contact` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`Household_ID`),
  KEY `household_ibfk_1` (`Cell_ID`),
  CONSTRAINT `household_ibfk_1` FOREIGN KEY (`Cell_ID`) REFERENCES `cell` (`Cell_ID`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `recyclingcenter`
--

DROP TABLE IF EXISTS `recyclingcenter`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `recyclingcenter` (
  `Center_ID` int NOT NULL AUTO_INCREMENT,
  `Name` varchar(100) DEFAULT NULL,
  `Location` varchar(200) DEFAULT NULL,
  `Capacity` decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (`Center_ID`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `route`
--

DROP TABLE IF EXISTS `route`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `route` (
  `Route_ID` int NOT NULL AUTO_INCREMENT,
  `Start_Point` varchar(100) DEFAULT NULL,
  `End_Point` varchar(100) DEFAULT NULL,
  `Schedule` date DEFAULT NULL,
  PRIMARY KEY (`Route_ID`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sector`
--

DROP TABLE IF EXISTS `sector`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sector` (
  `Sector_ID` int NOT NULL AUTO_INCREMENT,
  `District_ID` int NOT NULL,
  `S_NAME` varchar(100) NOT NULL,
  PRIMARY KEY (`Sector_ID`),
  KEY `District_ID` (`District_ID`),
  CONSTRAINT `sector_ibfk_1` FOREIGN KEY (`District_ID`) REFERENCES `district` (`District_ID`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `truckroute`
--

DROP TABLE IF EXISTS `truckroute`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `truckroute` (
  `TruckRoute_ID` int NOT NULL AUTO_INCREMENT,
  `Truck_ID` int NOT NULL,
  `Route_ID` int NOT NULL,
  PRIMARY KEY (`TruckRoute_ID`),
  UNIQUE KEY `Truck_ID` (`Truck_ID`,`Route_ID`),
  KEY `Route_ID` (`Route_ID`),
  CONSTRAINT `truckroute_ibfk_1` FOREIGN KEY (`Truck_ID`) REFERENCES `collectiontruck` (`Truck_ID`),
  CONSTRAINT `truckroute_ibfk_2` FOREIGN KEY (`Route_ID`) REFERENCES `route` (`Route_ID`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `wastebin`
--

DROP TABLE IF EXISTS `wastebin`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `wastebin` (
  `Bin_ID` int NOT NULL AUTO_INCREMENT,
  `Household_ID` int NOT NULL,
  `Capacity` decimal(10,2) DEFAULT NULL,
  `Type` varchar(50) DEFAULT NULL,
  `Location` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`Bin_ID`),
  KEY `Household_ID` (`Household_ID`),
  CONSTRAINT `wastebin_ibfk_1` FOREIGN KEY (`Household_ID`) REFERENCES `household` (`Household_ID`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `wastecollection`
--

DROP TABLE IF EXISTS `wastecollection`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `wastecollection` (
  `Collection_ID` int NOT NULL AUTO_INCREMENT,
  `Bin_ID` int NOT NULL,
  `TruckRoute_ID` int NOT NULL,
  `Center_ID` int NOT NULL,
  `Collection_Date` date DEFAULT NULL,
  `Weight` decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (`Collection_ID`),
  KEY `Bin_ID` (`Bin_ID`),
  KEY `TruckRoute_ID` (`TruckRoute_ID`),
  KEY `Center_ID` (`Center_ID`),
  KEY `idx_weight` (`Weight`),
  CONSTRAINT `wastecollection_ibfk_1` FOREIGN KEY (`Bin_ID`) REFERENCES `wastebin` (`Bin_ID`) ON DELETE CASCADE,
  CONSTRAINT `wastecollection_ibfk_2` FOREIGN KEY (`TruckRoute_ID`) REFERENCES `truckroute` (`TruckRoute_ID`),
  CONSTRAINT `wastecollection_ibfk_3` FOREIGN KEY (`Center_ID`) REFERENCES `recyclingcenter` (`Center_ID`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-03-14 17:55:24
