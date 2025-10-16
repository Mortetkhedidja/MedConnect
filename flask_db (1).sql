-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Hôte : 127.0.0.1
-- Généré le : jeu. 16 oct. 2025 à 20:28
-- Version du serveur : 10.4.32-MariaDB
-- Version de PHP : 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de données : `flask_db`
--

-- --------------------------------------------------------

--
-- Structure de la table `emergencies`
--

CREATE TABLE `emergencies` (
  `id` int(11) NOT NULL,
  `patient_id` int(11) NOT NULL,
  `status` enum('RAISED','IN_PROGRESS','RESOLVED') NOT NULL DEFAULT 'RAISED',
  `raised_by` varchar(255) DEFAULT NULL,
  `raised_at` datetime DEFAULT current_timestamp(),
  `in_progress_by` varchar(255) DEFAULT NULL,
  `in_progress_at` datetime DEFAULT NULL,
  `resolved_by` varchar(255) DEFAULT NULL,
  `resolved_at` datetime DEFAULT NULL,
  `sent_to` varchar(100) DEFAULT 'lab,radiology,neurologist'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `emergencies`
--

INSERT INTO `emergencies` (`id`, `patient_id`, `status`, `raised_by`, `raised_at`, `in_progress_by`, `in_progress_at`, `resolved_by`, `resolved_at`, `sent_to`) VALUES
(1, 1, 'IN_PROGRESS', 'doc1', '2025-10-10 21:09:59', 'lab1', '2025-10-10 21:15:52', NULL, NULL, 'lab,radiology,neurologist'),
(2, 3, 'IN_PROGRESS', 'doc1', '2025-10-16 18:46:12', 'lab1', '2025-10-16 18:47:58', NULL, NULL, 'lab,radiology,neurologist');

-- --------------------------------------------------------

--
-- Structure de la table `erdoctor_treatments`
--

CREATE TABLE `erdoctor_treatments` (
  `id` int(11) NOT NULL,
  `patient_id` int(11) NOT NULL,
  `final_treatment` text DEFAULT NULL,
  `doctor_name` varchar(100) DEFAULT NULL,
  `date_submitted` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `erdoctor_treatments`
--

INSERT INTO `erdoctor_treatments` (`id`, `patient_id`, `final_treatment`, `doctor_name`, `date_submitted`) VALUES
(1, 1, 'Patient stabilized, prescribed follow-up in 2 weeks.', 'Amina benali', '2025-10-10 21:25:59'),
(2, 2, 'No life-threatening condition detected. Discharged with dietary advice and pain medication. Scheduled follow-up in 3 days', 'Amina benali', '2025-10-11 21:07:22'),
(3, 3, 'Hospitalized for intensive stroke management', 'amina benali', '2025-10-16 19:11:23'),
(4, 4, 'Discharged with rest recommendation', 'amina benali', '2025-10-16 19:20:35');

-- --------------------------------------------------------

--
-- Structure de la table `lab_results`
--

CREATE TABLE `lab_results` (
  `id` int(11) NOT NULL,
  `name` text NOT NULL,
  `patient_id` int(11) DEFAULT NULL,
  `symptom` text NOT NULL,
  `test_name` varchar(100) DEFAULT NULL,
  `result` text DEFAULT NULL,
  `result_time` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `lab_results`
--

INSERT INTO `lab_results` (`id`, `name`, `patient_id`, `symptom`, `test_name`, `result`, `result_time`) VALUES
(1, 'Mohamed karim', 1, 'Chest pain, shortness of breath', 'Blood Sugar', '140 mg/dL', '2025-10-10 20:16:53'),
(2, 'Sarah Benali', 2, 'Severe headache and dizziness', 'Blood Pressure', '160/100 mmHg', '2025-10-11 19:58:53'),
(3, 'Sarah Benali', 2, 'Severe headache and dizziness', 'Glucose', '90 mg/dL', '2025-10-11 19:58:53'),
(4, 'youcef hadad', 3, 'Weakness in left arm, slurred speech', 'Blood sugar', '180 mg/dl ', '2025-10-16 17:49:26'),
(5, 'Sara Mechri', 4, 'Tingling in hands, mild confusion', 'Potassium', 'Normal', '2025-10-16 18:17:24');

-- --------------------------------------------------------

--
-- Structure de la table `neuro_diagnosis`
--

CREATE TABLE `neuro_diagnosis` (
  `id` int(11) NOT NULL,
  `name` varchar(500) NOT NULL,
  `patient_id` int(11) DEFAULT NULL,
  `diagnosis` text DEFAULT NULL,
  `treatment` text DEFAULT NULL,
  `diagnosis_time` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `neuro_diagnosis`
--

INSERT INTO `neuro_diagnosis` (`id`, `name`, `patient_id`, `diagnosis`, `treatment`, `diagnosis_time`) VALUES
(1, 'Mohamed karim', 1, 'Mild migraine due to stress', 'Prescribed Paracetamol 500mg and rest for 2 days', '2025-10-10 20:25:21'),
(2, 'Sarah Benali', 2, 'No neurological issues', 'Symptomatic treatment, observation', '2025-10-11 20:02:17'),
(3, 'youcef hadad', 3, 'Ischemic stroke', 'Clopidogrel + physiotherapy', '2025-10-16 17:53:23'),
(4, 'Sara Mechri', 4, 'Stress-related fatigue', 'Rest, hydration', '2025-10-16 18:20:05');

-- --------------------------------------------------------

--
-- Structure de la table `notifications`
--

CREATE TABLE `notifications` (
  `id` int(11) NOT NULL,
  `patient_id` int(11) DEFAULT NULL,
  `triggered_by` varchar(50) DEFAULT NULL,
  `sent_to` varchar(100) DEFAULT NULL,
  `alert_time` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Structure de la table `patients`
--

CREATE TABLE `patients` (
  `id` int(11) NOT NULL,
  `full_name` varchar(100) DEFAULT NULL,
  `age` int(11) DEFAULT NULL,
  `gender` enum('Male','Female') DEFAULT NULL,
  `national_id` varchar(20) DEFAULT NULL,
  `symptoms` text DEFAULT NULL,
  `stroke_suspected` tinyint(1) DEFAULT 0,
  `registration_time` timestamp NOT NULL DEFAULT current_timestamp(),
  `pain_start_date` datetime DEFAULT NULL,
  `emergency` tinyint(1) DEFAULT 0,
  `status` varchar(50) DEFAULT 'OPEN'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `patients`
--

INSERT INTO `patients` (`id`, `full_name`, `age`, `gender`, `national_id`, `symptoms`, `stroke_suspected`, `registration_time`, `pain_start_date`, `emergency`, `status`) VALUES
(1, 'Mohamed karim', 40, 'Male', '123456789', 'Chest pain, shortness of breath', 1, '2025-10-10 20:09:59', '2025-10-23 12:09:00', 0, 'CLOSED'),
(2, 'Sarah Benali', 45, 'Female', '4587936215', 'Severe headache and dizziness', 0, '2025-10-11 19:54:29', '2025-10-09 12:55:00', 0, 'CLOSED'),
(3, 'youcef hadad', 65, 'Male', '654987321', 'Weakness in left arm, slurred speech', 1, '2025-10-16 17:46:12', '2025-10-10 13:45:00', 0, 'CLOSED'),
(4, 'Sara Mechri', 47, 'Female', '321654987', 'Tingling in hands, mild confusion', 0, '2025-10-16 18:15:59', '2025-10-11 12:15:00', 0, 'CLOSED');

-- --------------------------------------------------------

--
-- Structure de la table `patient_info`
--

CREATE TABLE `patient_info` (
  `id` int(11) NOT NULL,
  `full_name` varchar(100) DEFAULT NULL,
  `age` int(11) DEFAULT NULL,
  `gender` varchar(10) DEFAULT NULL,
  `national_id` varchar(20) DEFAULT NULL,
  `sent_to` varchar(100) NOT NULL,
  `registration_time` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Structure de la table `radiology_reports`
--

CREATE TABLE `radiology_reports` (
  `id` int(11) NOT NULL,
  `name` varchar(500) NOT NULL,
  `patient_id` int(11) NOT NULL,
  `symptom` text NOT NULL,
  `image_url` varchar(255) DEFAULT NULL,
  `findings` text DEFAULT NULL,
  `report_time` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `radiology_reports`
--

INSERT INTO `radiology_reports` (`id`, `name`, `patient_id`, `symptom`, `image_url`, `findings`, `report_time`) VALUES
(1, 'Mohamed karim', 1, 'Chest pain, shortness of breath', 'IMAGE.png', 'Slight enlargement of the heart silhouette', '2025-10-10 20:20:32'),
(2, 'Sarah Benali', 2, 'Severe headache and dizziness', 'image2.png', 'Small clot in left temporal lobe', '2025-10-11 19:59:52'),
(3, 'youcef hadad', 3, 'Weakness in left arm, slurred speech', 'IMAGE.png', 'CT scan shows right hemisphere infarction', '2025-10-16 17:51:23'),
(4, 'Sara Mechri', 4, 'Tingling in hands, mild confusion', 'IMAGE.png', 'MRI shows no abnormality', '2025-10-16 18:18:48');

-- --------------------------------------------------------

--
-- Structure de la table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('ERdoctor','lab','radiology','neurologist','admin','reception') NOT NULL,
  `full_name` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `role`, `full_name`) VALUES
(1, 'doc1', 'scrypt:32768:8:1$tp4J3M4cNih1dTDw$5109640872eaf4433c28d6fe3feb8a3b90ad617ab22e669e8bea5fc704384ec665b7e677cf6f2bad59561295d2a0a4e86c29c1103317d4dcf8f54ce36f05214b', 'ERdoctor', 'amina benali'),
(3, 'lab1', 'scrypt:32768:8:1$tp4J3M4cNih1dTDw$5109640872eaf4433c28d6fe3feb8a3b90ad617ab22e669e8bea5fc704384ec665b7e677cf6f2bad59561295d2a0a4e86c29c1103317d4dcf8f54ce36f05214b', 'lab', 'karim bensaid'),
(4, 'radio1', 'scrypt:32768:8:1$mdtjZw75PDocOshp$41be375023644fbb4ff9685d018087a1624244275ebcc801e5c00fab27fa5b42b3f4ac62ea67960af8c94e0bf1e6fb21900d58c68c6b64efef76ad2a0ecf8237', 'radiology', 'nour elhouda lahlou'),
(5, 'neuro1', 'scrypt:32768:8:1$ZsRdoF4lwl9wtfS3$771ea50c562e9c97bd793ee144c1ef7dea771a4fa3ae9be8c53570427d5a2c4896f21e9f629a75c81c5861a6b452ce7591cddcdd57d27f654b7f08334a50d002', 'neurologist', 'Selim ziane'),
(6, 'rec1', 'scrypt:32768:8:1$tp4J3M4cNih1dTDw$5109640872eaf4433c28d6fe3feb8a3b90ad617ab22e669e8bea5fc704384ec665b7e677cf6f2bad59561295d2a0a4e86c29c1103317d4dcf8f54ce36f05214b', 'reception', 'bouziane ahlam');

--
-- Index pour les tables déchargées
--

--
-- Index pour la table `emergencies`
--
ALTER TABLE `emergencies`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_emergencies_patient` (`patient_id`);

--
-- Index pour la table `erdoctor_treatments`
--
ALTER TABLE `erdoctor_treatments`
  ADD PRIMARY KEY (`id`),
  ADD KEY `patient_id` (`patient_id`);

--
-- Index pour la table `lab_results`
--
ALTER TABLE `lab_results`
  ADD PRIMARY KEY (`id`),
  ADD KEY `patient_id` (`patient_id`);

--
-- Index pour la table `neuro_diagnosis`
--
ALTER TABLE `neuro_diagnosis`
  ADD PRIMARY KEY (`id`),
  ADD KEY `patient_id` (`patient_id`);

--
-- Index pour la table `notifications`
--
ALTER TABLE `notifications`
  ADD PRIMARY KEY (`id`),
  ADD KEY `patient_id` (`patient_id`);

--
-- Index pour la table `patients`
--
ALTER TABLE `patients`
  ADD PRIMARY KEY (`id`);

--
-- Index pour la table `patient_info`
--
ALTER TABLE `patient_info`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `national_id` (`national_id`);

--
-- Index pour la table `radiology_reports`
--
ALTER TABLE `radiology_reports`
  ADD PRIMARY KEY (`id`),
  ADD KEY `patient_id` (`patient_id`);

--
-- Index pour la table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT pour les tables déchargées
--

--
-- AUTO_INCREMENT pour la table `emergencies`
--
ALTER TABLE `emergencies`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT pour la table `erdoctor_treatments`
--
ALTER TABLE `erdoctor_treatments`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT pour la table `lab_results`
--
ALTER TABLE `lab_results`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT pour la table `neuro_diagnosis`
--
ALTER TABLE `neuro_diagnosis`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT pour la table `notifications`
--
ALTER TABLE `notifications`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT pour la table `patients`
--
ALTER TABLE `patients`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT pour la table `patient_info`
--
ALTER TABLE `patient_info`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT pour la table `radiology_reports`
--
ALTER TABLE `radiology_reports`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT pour la table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- Contraintes pour les tables déchargées
--

--
-- Contraintes pour la table `emergencies`
--
ALTER TABLE `emergencies`
  ADD CONSTRAINT `fk_emergencies_patient` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`) ON DELETE CASCADE;

--
-- Contraintes pour la table `erdoctor_treatments`
--
ALTER TABLE `erdoctor_treatments`
  ADD CONSTRAINT `erdoctor_treatments_ibfk_1` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`);

--
-- Contraintes pour la table `lab_results`
--
ALTER TABLE `lab_results`
  ADD CONSTRAINT `lab_results_ibfk_1` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`) ON DELETE CASCADE;

--
-- Contraintes pour la table `neuro_diagnosis`
--
ALTER TABLE `neuro_diagnosis`
  ADD CONSTRAINT `neuro_diagnosis_ibfk_1` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`) ON DELETE CASCADE;

--
-- Contraintes pour la table `notifications`
--
ALTER TABLE `notifications`
  ADD CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`) ON DELETE CASCADE;

--
-- Contraintes pour la table `radiology_reports`
--
ALTER TABLE `radiology_reports`
  ADD CONSTRAINT `radiology_reports_ibfk_1` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
