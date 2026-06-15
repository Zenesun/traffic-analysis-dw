CREATE DATABASE IF NOT EXISTS saobracaj_dw;
USE saobracaj_dw;

CREATE TABLE IF NOT EXISTS dim_vrijeme (
    datum_id INT PRIMARY KEY,
    datum DATE NOT NULL,
    dan INT NOT NULL,
    dan_u_sedmici VARCHAR(15) NOT NULL,
    mjesec INT NOT NULL,
    naziv_mjeseca VARCHAR(15) NOT NULL,
    kvartal INT NOT NULL,
    godina INT NOT NULL
);


CREATE TABLE IF NOT EXISTS dim_brojac (
    brojac_id INT AUTO_INCREMENT PRIMARY KEY,
    kljuc VARCHAR(50) NULL,
    brojac VARCHAR(30) NOT NULL,
    opstina VARCHAR(20) NOT NULL,
    region VARCHAR(10) NOT NULL,
    vazi_od DATE NOT NULL DEFAULT '1900-01-01',
    vazi_do DATE NULL,
    je_aktuelan TINYINT NOT NULL DEFAULT 1,
    verzija INT NOT NULL DEFAULT 1
);


CREATE TABLE IF NOT EXISTS dim_vozilo (
    vozilo_id INT AUTO_INCREMENT PRIMARY KEY,
    tip_vozila CHAR(2) NOT NULL,
    razred_vozila VARCHAR(10) NOT NULL,
    opis_vozila VARCHAR(200) NOT NULL
);


CREATE TABLE IF NOT EXISTS fact_saobracaj (
    datum_id INT NOT NULL,
    brojac_id INT NOT NULL,
    vozilo_id INT NOT NULL,
    suma INT DEFAULT NULL,
    vavg INT DEFAULT NULL,
    PRIMARY KEY (datum_id, brojac_id, vozilo_id),
    FOREIGN KEY (datum_id) REFERENCES dim_vrijeme(datum_id),
    FOREIGN KEY (brojac_id) REFERENCES dim_brojac(brojac_id),
    FOREIGN KEY (vozilo_id) REFERENCES dim_vozilo(vozilo_id)
);