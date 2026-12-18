CREATE USER IF NOT EXISTS 'user_red_social'@'localhost' IDENTIFIED BY 'RedSocial2026*';
CREATE USER IF NOT EXISTS 'user_red_social'@'127.0.0.1' IDENTIFIED BY 'RedSocial2026*';

GRANT ALL PRIVILEGES ON mini_red_social.* TO 'user_red_social'@'localhost';
GRANT ALL PRIVILEGES ON mini_red_social.* TO 'user_red_social'@'127.0.0.1';

FLUSH PRIVILEGES;