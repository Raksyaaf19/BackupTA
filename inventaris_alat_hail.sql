-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Apr 30, 2026 at 06:50 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `inventaris_alat_hail`
--

-- --------------------------------------------------------

--
-- Table structure for table `alat_hail`
--

CREATE TABLE `alat_hail` (
  `Kode_Alat_Hail` varchar(10) NOT NULL,
  `Nama_Alat_Hail` varchar(10) NOT NULL,
  `Spesifikasi_Hail` varchar(150) DEFAULT NULL,
  `Gambar_Alat_Hail` varchar(255) DEFAULT NULL,
  `Status_Aktif_Hail` enum('Aktif','Tidak Aktif','Rusak') NOT NULL,
  `Tanggal_Masuk_Hail` date NOT NULL,
  `Sumber_Alat_Hail` varchar(100) DEFAULT NULL,
  `Kode_Ruangan_Hail` varchar(10) NOT NULL,
  `Kode_Mebeler_Hail` varchar(10) NOT NULL,
  `Keterangan_Hail` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `alat_hail`
--

INSERT INTO `alat_hail` (`Kode_Alat_Hail`, `Nama_Alat_Hail`, `Spesifikasi_Hail`, `Gambar_Alat_Hail`, `Status_Aktif_Hail`, `Tanggal_Masuk_Hail`, `Sumber_Alat_Hail`, `Kode_Ruangan_Hail`, `Kode_Mebeler_Hail`, `Keterangan_Hail`) VALUES
('ALT001', 'PC RPL 01', 'Intel Core i7-11700, RAM 16GB, SSD 512GB, Windows 11', 'pc_rpl_01.jpg', 'Aktif', '2022-08-01', 'Pengadaan APBD 2022', 'RUA001', 'MEB001', 'Komputer siswa Lab RPL 1 nomor 1'),
('ALT002', 'PC RPL 02', 'Intel Core i7-11700, RAM 16GB, SSD 512GB, Windows 11', 'pc_rpl_02.jpg', 'Aktif', '2022-08-01', 'Pengadaan APBD 2022', 'RUA001', 'MEB001', 'Komputer siswa Lab RPL 1 nomor 2'),
('ALT003', 'Switch 01', 'Cisco Catalyst 2960, 24 Port, Layer 2', 'switch_01.jpg', 'Aktif', '2020-03-10', 'Hibah Dinas Pendidikan', 'RUA002', 'MEB002', 'Switch utama jaringan Lab RPL'),
('ALT004', 'mmp', '-', 'WhatsApp_Image_2026-04-20_at_12.27.07_PM.jpeg', 'Tidak Aktif', '2026-04-01', 'ppp', 'RUA001', 'MEB001', 'pp');

-- --------------------------------------------------------

--
-- Table structure for table `jurusan_hail`
--

CREATE TABLE `jurusan_hail` (
  `Kode_Jurusan_Hail` varchar(10) NOT NULL,
  `Nama_Jurusan_Hail` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `jurusan_hail`
--

INSERT INTO `jurusan_hail` (`Kode_Jurusan_Hail`, `Nama_Jurusan_Hail`) VALUES
('ANM', 'Animasi'),
('DKV', 'Desain Komunikasi Visual'),
('MEKA', 'Mekatronika'),
('RPL', 'Rekayasa Perangkat Lunak'),
('TKI', 'Teknik Kimia'),
('TP', 'Teknik Permesinan'),
('UMUM', 'Umum');

-- --------------------------------------------------------

--
-- Table structure for table `maintenance_hail`
--

CREATE TABLE `maintenance_hail` (
  `Kode_Maintenance_Hail` varchar(10) NOT NULL,
  `Kode_Alat_Hail` varchar(10) NOT NULL,
  `NIP_Hail` varchar(20) NOT NULL,
  `Tanggal_Mulai_Hail` date NOT NULL,
  `Tanggal_Selesai_Hail` date NOT NULL,
  `Status_Hail` enum('Proses','Selesai') NOT NULL,
  `Hasil_Maintenance_Hail` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `maintenance_hail`
--

INSERT INTO `maintenance_hail` (`Kode_Maintenance_Hail`, `Kode_Alat_Hail`, `NIP_Hail`, `Tanggal_Mulai_Hail`, `Tanggal_Selesai_Hail`, `Status_Hail`, `Hasil_Maintenance_Hail`) VALUES
('MNT001', 'ALT001', '1002', '2026-03-12', '2026-04-23', 'Proses', 'Diperbaiki');

-- --------------------------------------------------------

--
-- Table structure for table `mebeler_hail`
--

CREATE TABLE `mebeler_hail` (
  `Kode_Mebeler_Hail` varchar(10) NOT NULL,
  `Nama_Mebeler_Hail` varchar(100) NOT NULL,
  `Gambar_Mebeler_Hail` varchar(255) DEFAULT NULL,
  `Kode_Jurusan_Hail` varchar(10) NOT NULL,
  `Keterangan_Mebeler_Hail` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `mebeler_hail`
--

INSERT INTO `mebeler_hail` (`Kode_Mebeler_Hail`, `Nama_Mebeler_Hail`, `Gambar_Mebeler_Hail`, `Kode_Jurusan_Hail`, `Keterangan_Mebeler_Hail`) VALUES
('MEB001', 'Meja Komputer Lab RPL 1', 'meja_rpl1.jpg', 'RPL', 'Meja komputer panjang di Lab RPL 1'),
('MEB002', 'Rak Server RPL', 'rak_server_rpl.jpg', 'RPL', 'Rak penyimpanan server dan perangkat jaringan'),
('MEB003', 'Meja Komputer Lab DKV', 'meja_dkv.jpg', 'DKV', 'Meja komputer di Lab DKV');

-- --------------------------------------------------------

--
-- Table structure for table `monitoring_kondisi_hail`
--

CREATE TABLE `monitoring_kondisi_hail` (
  `Kode_Monitoring_Hail` varchar(10) NOT NULL,
  `Kode_Alat_Hail` varchar(10) NOT NULL,
  `Tanggal_Cek_Hail` date NOT NULL,
  `Kondisi_Hail` enum('Baik','Rusak Ringan','Rusak Berat') NOT NULL,
  `Keterangan_Hail` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `monitoring_kondisi_hail`
--

INSERT INTO `monitoring_kondisi_hail` (`Kode_Monitoring_Hail`, `Kode_Alat_Hail`, `Tanggal_Cek_Hail`, `Kondisi_Hail`, `Keterangan_Hail`) VALUES
('MON001', 'ALT001', '2026-01-08', 'Baik', 'Sistem berjalan normal, semua software terpasang'),
('MON002', 'ALT002', '2026-01-08', 'Rusak Ringan', 'Sistem berjalan normal, semua software terpasang'),
('MON003', 'ALT003', '2026-01-08', 'Rusak Berat', 'Semua 24 port aktif, firmware sudah diperbarui');

-- --------------------------------------------------------

--
-- Table structure for table `peminjaman_hail`
--

CREATE TABLE `peminjaman_hail` (
  `Kode_Pinjam_Hail` varchar(10) NOT NULL,
  `Kode_Alat_Hail` varchar(10) NOT NULL,
  `NIP_Hail` varchar(20) NOT NULL,
  `Tanggal_Pinjam_Hail` date NOT NULL,
  `Tanggal_Kembali_Hail` date DEFAULT NULL,
  `Status_Hail` enum('Dipinjam','Dikembalikan') NOT NULL,
  `Keterangan_Hail` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `peminjaman_hail`
--

INSERT INTO `peminjaman_hail` (`Kode_Pinjam_Hail`, `Kode_Alat_Hail`, `NIP_Hail`, `Tanggal_Pinjam_Hail`, `Tanggal_Kembali_Hail`, `Status_Hail`, `Keterangan_Hail`) VALUES
('PNJ001', 'ALT002', '1002', '2026-04-01', '2026-04-09', 'Dipinjam', 'Sedang dipinjam'),
('PNJ002', 'ALT001', '1003', '2026-04-09', '2026-04-16', 'Dipinjam', 'pp');

-- --------------------------------------------------------

--
-- Table structure for table `pengajuan_penghancuran_hail`
--

CREATE TABLE `pengajuan_penghancuran_hail` (
  `Kode_Pengajuan_Hail` varchar(10) NOT NULL,
  `Kode_Alat_Hail` varchar(10) NOT NULL,
  `NIP_Hail` varchar(20) NOT NULL,
  `Tanggal_Pengajuan_Hail` date NOT NULL,
  `Alasan_Hail` varchar(150) DEFAULT NULL,
  `Status_Hail` enum('Menunggu','Disetujui','Ditolak') NOT NULL,
  `NIP_Penyetuju_Hail` varchar(20) NOT NULL,
  `Tanggal_Keputusan_Hail` date NOT NULL,
  `Catatan_Hail` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `pengajuan_penghancuran_hail`
--

INSERT INTO `pengajuan_penghancuran_hail` (`Kode_Pengajuan_Hail`, `Kode_Alat_Hail`, `NIP_Hail`, `Tanggal_Pengajuan_Hail`, `Alasan_Hail`, `Status_Hail`, `NIP_Penyetuju_Hail`, `Tanggal_Keputusan_Hail`, `Catatan_Hail`) VALUES
('PGJ001', 'ALT003', '1003', '2026-01-28', 'GPU rusak total, biaya perbaikan melebihi 80% harga unit baru', 'Disetujui', '1003', '2026-02-03', 'Disetujui untuk dihapus dari inventaris');

-- --------------------------------------------------------

--
-- Table structure for table `penghancuran_hail`
--

CREATE TABLE `penghancuran_hail` (
  `Kode_Penghancuran_Hail` varchar(10) NOT NULL,
  `Kode_Pengajuan_Hail` varchar(10) NOT NULL,
  `Kode_Alat_Hail` varchar(10) NOT NULL,
  `Tanggal_Penghancuran_Hail` date NOT NULL,
  `Nomor_Surat_Hail` varchar(50) NOT NULL,
  `File_Surat_Hail` varchar(255) DEFAULT NULL,
  `NIP_Pelaksana_Hail` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `penghancuran_hail`
--

INSERT INTO `penghancuran_hail` (`Kode_Penghancuran_Hail`, `Kode_Pengajuan_Hail`, `Kode_Alat_Hail`, `Tanggal_Penghancuran_Hail`, `Nomor_Surat_Hail`, `File_Surat_Hail`, `NIP_Pelaksana_Hail`) VALUES
('HCR001', 'PGJ001', 'ALT003', '2026-02-10', 'SK/INV/001/II/2026', 'sk_penghancuran_alt005.pdf', '1003');

-- --------------------------------------------------------

--
-- Table structure for table `perpindahan_hail`
--

CREATE TABLE `perpindahan_hail` (
  `Kode_Pindah_Hail` varchar(10) NOT NULL,
  `Kode_Alat_Hail` varchar(10) NOT NULL,
  `Ruangan_Asal_Hail` varchar(10) NOT NULL,
  `Ruangan_Tujuan_Hail` varchar(10) NOT NULL,
  `Tanggal_Pindah_Hail` date NOT NULL,
  `NIP_Hail` varchar(20) NOT NULL,
  `Keterangan_Hail` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `perpindahan_hail`
--

INSERT INTO `perpindahan_hail` (`Kode_Pindah_Hail`, `Kode_Alat_Hail`, `Ruangan_Asal_Hail`, `Ruangan_Tujuan_Hail`, `Tanggal_Pindah_Hail`, `NIP_Hail`, `Keterangan_Hail`) VALUES
('PND001', 'ALT003', 'RUA002', 'RUA001', '2024-07-20', '1002', 'Switch dipindah ke Lab RPL 1 sebagai switch utama menggantikan unit lama'),
('PND002', 'ALT012', 'RUA002', 'RUA001', '2025-01-10', '1003', 'Jangka sorong dikembalikan ke bengkel setelah disimpan di ruang guru');

-- --------------------------------------------------------

--
-- Table structure for table `ruangan_hail`
--

CREATE TABLE `ruangan_hail` (
  `Kode_Ruangan_Hail` varchar(10) NOT NULL,
  `Nama_Ruangan_Hail` varchar(100) NOT NULL,
  `Kode_Jurusan_Hail` varchar(10) NOT NULL,
  `Panjang_Ruangan_Hail` float DEFAULT NULL,
  `Lebar_Ruangan_Hail` float DEFAULT NULL,
  `Keterangan_Hail` varchar(150) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ruangan_hail`
--

INSERT INTO `ruangan_hail` (`Kode_Ruangan_Hail`, `Nama_Ruangan_Hail`, `Kode_Jurusan_Hail`, `Panjang_Ruangan_Hail`, `Lebar_Ruangan_Hail`, `Keterangan_Hail`) VALUES
('RUA001', 'Lab RPL 1', 'RPL', 10, 8, 'Laboratorium utama RPL'),
('RUA002', 'Lab RPL 2', 'RPL', 9, 7.5, 'Laboratorium cadangan RPL'),
('RUA003', 'Lab DKV', 'DKV', 10.5, 8, 'Laboratorium desain komunikasi visual');

-- --------------------------------------------------------

--
-- Table structure for table `users_hail`
--

CREATE TABLE `users_hail` (
  `NIP_Hail` varchar(20) NOT NULL,
  `Password_Hail` varchar(100) NOT NULL,
  `Nama_User_Hail` varchar(100) NOT NULL,
  `Role_Hail` enum('Admin','Kejuruan|Umum','WakaSapras') NOT NULL,
  `Kode_Jurusan_Hail` varchar(10) DEFAULT NULL,
  `Keterangan_Hail` varchar(225) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users_hail`
--

INSERT INTO `users_hail` (`NIP_Hail`, `Password_Hail`, `Nama_User_Hail`, `Role_Hail`, `Kode_Jurusan_Hail`, `Keterangan_Hail`) VALUES
('1001', '1001', 'Raya', 'Admin', 'UMUM', ''),
('1002', '1002', 'Raka', 'Kejuruan|Umum', 'RPL', ''),
('1003', '1003', 'Rana', 'Kejuruan|Umum', 'DKV', ''),
('1004', '1004', 'Irma', 'WakaSapras', 'UMUM', 'Waka Sapras');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `alat_hail`
--
ALTER TABLE `alat_hail`
  ADD PRIMARY KEY (`Kode_Alat_Hail`),
  ADD KEY `Kode_Ruangan_Hail` (`Kode_Ruangan_Hail`,`Kode_Mebeler_Hail`),
  ADD KEY `Kode_Mebeler_Hail` (`Kode_Mebeler_Hail`);

--
-- Indexes for table `jurusan_hail`
--
ALTER TABLE `jurusan_hail`
  ADD PRIMARY KEY (`Kode_Jurusan_Hail`);

--
-- Indexes for table `maintenance_hail`
--
ALTER TABLE `maintenance_hail`
  ADD PRIMARY KEY (`Kode_Maintenance_Hail`),
  ADD KEY `Kode_Alat_Hail` (`Kode_Alat_Hail`,`NIP_Hail`),
  ADD KEY `NIP_Hail` (`NIP_Hail`);

--
-- Indexes for table `mebeler_hail`
--
ALTER TABLE `mebeler_hail`
  ADD PRIMARY KEY (`Kode_Mebeler_Hail`),
  ADD KEY `Kode_Jurusan_Hail` (`Kode_Jurusan_Hail`);

--
-- Indexes for table `monitoring_kondisi_hail`
--
ALTER TABLE `monitoring_kondisi_hail`
  ADD PRIMARY KEY (`Kode_Monitoring_Hail`),
  ADD KEY `Kode_Alat_Hail` (`Kode_Alat_Hail`);

--
-- Indexes for table `peminjaman_hail`
--
ALTER TABLE `peminjaman_hail`
  ADD PRIMARY KEY (`Kode_Pinjam_Hail`),
  ADD KEY `Kode_Alat_Hail` (`Kode_Alat_Hail`,`NIP_Hail`),
  ADD KEY `NIP_Hail` (`NIP_Hail`);

--
-- Indexes for table `pengajuan_penghancuran_hail`
--
ALTER TABLE `pengajuan_penghancuran_hail`
  ADD PRIMARY KEY (`Kode_Pengajuan_Hail`),
  ADD KEY `Kode_Alat_Hail` (`Kode_Alat_Hail`,`NIP_Hail`,`NIP_Penyetuju_Hail`),
  ADD KEY `NIP_Hail` (`NIP_Hail`),
  ADD KEY `NIP_Penyetuju_Hail` (`NIP_Penyetuju_Hail`);

--
-- Indexes for table `penghancuran_hail`
--
ALTER TABLE `penghancuran_hail`
  ADD PRIMARY KEY (`Kode_Penghancuran_Hail`),
  ADD KEY `Kode_Pengajuan_Hail` (`Kode_Pengajuan_Hail`,`Kode_Alat_Hail`,`NIP_Pelaksana_Hail`),
  ADD KEY `Kode_Alat_Hail` (`Kode_Alat_Hail`),
  ADD KEY `NIP_Pelaksana_Hail` (`NIP_Pelaksana_Hail`);

--
-- Indexes for table `perpindahan_hail`
--
ALTER TABLE `perpindahan_hail`
  ADD PRIMARY KEY (`Kode_Pindah_Hail`),
  ADD KEY `Kode_Alat_Hail` (`Kode_Alat_Hail`,`NIP_Hail`),
  ADD KEY `Ruangan_Tujuan_Hail` (`Ruangan_Tujuan_Hail`,`Ruangan_Asal_Hail`) USING BTREE,
  ADD KEY `Ruangan_Asal_Hail` (`Ruangan_Asal_Hail`),
  ADD KEY `NIP_Hail` (`NIP_Hail`);

--
-- Indexes for table `ruangan_hail`
--
ALTER TABLE `ruangan_hail`
  ADD PRIMARY KEY (`Kode_Ruangan_Hail`),
  ADD KEY `Kode_Jurusan_Hail` (`Kode_Jurusan_Hail`);

--
-- Indexes for table `users_hail`
--
ALTER TABLE `users_hail`
  ADD PRIMARY KEY (`NIP_Hail`),
  ADD KEY `Kode_Jurusan_Hail` (`Kode_Jurusan_Hail`);

--
-- Constraints for dumped tables
--

--
-- Constraints for table `alat_hail`
--
ALTER TABLE `alat_hail`
  ADD CONSTRAINT `alat_hail_ibfk_2` FOREIGN KEY (`Kode_Mebeler_Hail`) REFERENCES `mebeler_hail` (`Kode_Mebeler_Hail`),
  ADD CONSTRAINT `alat_hail_ibfk_3` FOREIGN KEY (`Kode_Ruangan_Hail`) REFERENCES `ruangan_hail` (`Kode_Ruangan_Hail`);

--
-- Constraints for table `maintenance_hail`
--
ALTER TABLE `maintenance_hail`
  ADD CONSTRAINT `maintenance_hail_ibfk_1` FOREIGN KEY (`NIP_Hail`) REFERENCES `users_hail` (`NIP_Hail`),
  ADD CONSTRAINT `maintenance_hail_ibfk_2` FOREIGN KEY (`Kode_Alat_Hail`) REFERENCES `alat_hail` (`Kode_Alat_Hail`);

--
-- Constraints for table `mebeler_hail`
--
ALTER TABLE `mebeler_hail`
  ADD CONSTRAINT `mebeler_hail_ibfk_1` FOREIGN KEY (`Kode_Jurusan_Hail`) REFERENCES `jurusan_hail` (`Kode_Jurusan_Hail`);

--
-- Constraints for table `monitoring_kondisi_hail`
--
ALTER TABLE `monitoring_kondisi_hail`
  ADD CONSTRAINT `fk_monitoring_alat` FOREIGN KEY (`Kode_Alat_Hail`) REFERENCES `alat_hail` (`Kode_Alat_Hail`);

--
-- Constraints for table `peminjaman_hail`
--
ALTER TABLE `peminjaman_hail`
  ADD CONSTRAINT `peminjaman_hail_ibfk_1` FOREIGN KEY (`Kode_Alat_Hail`) REFERENCES `alat_hail` (`Kode_Alat_Hail`),
  ADD CONSTRAINT `peminjaman_hail_ibfk_2` FOREIGN KEY (`NIP_Hail`) REFERENCES `users_hail` (`NIP_Hail`);

--
-- Constraints for table `pengajuan_penghancuran_hail`
--
ALTER TABLE `pengajuan_penghancuran_hail`
  ADD CONSTRAINT `pengajuan_penghancuran_hail_ibfk_1` FOREIGN KEY (`Kode_Alat_Hail`) REFERENCES `alat_hail` (`Kode_Alat_Hail`),
  ADD CONSTRAINT `pengajuan_penghancuran_hail_ibfk_2` FOREIGN KEY (`NIP_Hail`) REFERENCES `users_hail` (`NIP_Hail`),
  ADD CONSTRAINT `pengajuan_penghancuran_hail_ibfk_3` FOREIGN KEY (`NIP_Penyetuju_Hail`) REFERENCES `users_hail` (`NIP_Hail`);

--
-- Constraints for table `penghancuran_hail`
--
ALTER TABLE `penghancuran_hail`
  ADD CONSTRAINT `penghancuran_hail_ibfk_1` FOREIGN KEY (`Kode_Alat_Hail`) REFERENCES `alat_hail` (`Kode_Alat_Hail`),
  ADD CONSTRAINT `penghancuran_hail_ibfk_2` FOREIGN KEY (`Kode_Pengajuan_Hail`) REFERENCES `pengajuan_penghancuran_hail` (`Kode_Pengajuan_Hail`),
  ADD CONSTRAINT `penghancuran_hail_ibfk_3` FOREIGN KEY (`NIP_Pelaksana_Hail`) REFERENCES `users_hail` (`NIP_Hail`);

--
-- Constraints for table `perpindahan_hail`
--
ALTER TABLE `perpindahan_hail`
  ADD CONSTRAINT `perpindahan_hail_ibfk_1` FOREIGN KEY (`Ruangan_Asal_Hail`) REFERENCES `ruangan_hail` (`Kode_Ruangan_Hail`),
  ADD CONSTRAINT `perpindahan_hail_ibfk_2` FOREIGN KEY (`Ruangan_Tujuan_Hail`) REFERENCES `ruangan_hail` (`Kode_Ruangan_Hail`),
  ADD CONSTRAINT `perpindahan_hail_ibfk_3` FOREIGN KEY (`NIP_Hail`) REFERENCES `users_hail` (`NIP_Hail`);

--
-- Constraints for table `ruangan_hail`
--
ALTER TABLE `ruangan_hail`
  ADD CONSTRAINT `ruangan_hail_ibfk_1` FOREIGN KEY (`Kode_Jurusan_Hail`) REFERENCES `jurusan_hail` (`Kode_Jurusan_Hail`);

--
-- Constraints for table `users_hail`
--
ALTER TABLE `users_hail`
  ADD CONSTRAINT `users_hail_ibfk_1` FOREIGN KEY (`Kode_Jurusan_Hail`) REFERENCES `jurusan_hail` (`Kode_Jurusan_Hail`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
