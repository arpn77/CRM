-- =====================================================================
-- NexaCRM database schema and sample data
-- Target: MySQL 8.x or MariaDB 10.4+
--
-- Run from the project folder (Command Prompt):
--     mysql -u root -p < schema.sql
--
-- WARNING: this script drops and recreates the `customers` and `follow_ups`
-- tables so it can be re-run safely during development.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS crm_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE crm_db;

DROP TABLE IF EXISTS follow_ups;
DROP TABLE IF EXISTS customers;

-- ---------------------------------------------------------------------
-- Customers
-- ---------------------------------------------------------------------
CREATE TABLE customers (
    id                 INT UNSIGNED NOT NULL AUTO_INCREMENT,
    full_name          VARCHAR(100) NOT NULL,
    email              VARCHAR(150) NOT NULL,
    phone              VARCHAR(30)  DEFAULT NULL,
    company            VARCHAR(120) DEFAULT NULL,
    status             ENUM('Active', 'Pending', 'Lead', 'Inactive')
                       NOT NULL DEFAULT 'Lead',
    next_follow_up_date DATE        DEFAULT NULL,
    address            VARCHAR(255) DEFAULT NULL,
    notes              TEXT         NULL,
    created_at         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
                                    ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_customers_email (email),
    KEY idx_customers_status (status),
    KEY idx_customers_follow_up (next_follow_up_date)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Follow-up history. Each row is one conversation / note.
-- Deleting a customer removes their notes (ON DELETE CASCADE).
-- ---------------------------------------------------------------------
CREATE TABLE follow_ups (
    id                   INT UNSIGNED NOT NULL AUTO_INCREMENT,
    customer_id          INT UNSIGNED NOT NULL,
    note                 TEXT         NOT NULL,
    next_follow_up_date  DATE         DEFAULT NULL,
    created_at           TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_follow_ups_customer (customer_id, created_at),
    CONSTRAINT fk_follow_ups_customer
        FOREIGN KEY (customer_id) REFERENCES customers (id)
        ON DELETE CASCADE
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Sample customers (12 records, spread over the past few months)
-- Dates are relative to the day the script is imported so the dashboard
-- always shows meaningful "due today" and "overdue" follow-ups.
-- ---------------------------------------------------------------------
INSERT INTO customers
    (id, full_name, email, phone, company, status,
     next_follow_up_date, address, notes, created_at)
VALUES
    (1, 'Alice Johnson', 'alice.johnson@northwind.studio', '+1 (415) 555-0134',
     'Northwind Studio', 'Active',
     DATE_ADD(CURDATE(), INTERVAL 2 DAY),
     '500 Market Street, San Francisco, CA',
     'Interested in the annual plan. Wants a proposal covering 25 seats.',
     DATE_SUB(NOW(), INTERVAL 155 DAY)),

    (2, 'Marcus Lee', 'marcus.lee@brightline.co', '+1 (212) 555-0198',
     'Brightline Ltd', 'Pending',
     CURDATE(),
     '18 Hudson Yards, New York, NY',
     'Waiting on legal review of the service agreement.',
     DATE_SUB(NOW(), INTERVAL 130 DAY)),

    (3, 'Sofia Martinez', 'sofia.martinez@vertexlabs.io', '+1 (512) 555-0177',
     'Vertex Labs', 'Active',
     DATE_SUB(CURDATE(), INTERVAL 3 DAY),
     '220 Congress Avenue, Austin, TX',
     'Renewal conversation started. Needs usage report before the next call.',
     DATE_SUB(NOW(), INTERVAL 104 DAY)),

    (4, 'Ethan Brown', 'ethan.brown@bluepeak.finance', '+1 (312) 555-0142',
     'Bluepeak Finance', 'Lead',
     DATE_ADD(CURDATE(), INTERVAL 7 DAY),
     '77 West Wacker Drive, Chicago, IL',
     'Downloaded the pricing guide after a webinar. Qualify budget next.',
     DATE_SUB(NOW(), INTERVAL 88 DAY)),

    (5, 'Priya Nair', 'priya.nair@orbitmedia.com', '+1 (646) 555-0165',
     'Orbit Media', 'Active',
     NULL,
     '9 Flatiron Plaza, New York, NY',
     'Long-term client. Quarterly check-in scheduled by email.',
     DATE_SUB(NOW(), INTERVAL 71 DAY)),

    (6, 'Daniel Kim', 'daniel.kim@harborandco.com', '+1 (206) 555-0119',
     'Harbor & Co', 'Inactive',
     NULL,
     '1201 Western Avenue, Seattle, WA',
     'Paused for the current quarter. Revisit in the new year.',
     DATE_SUB(NOW(), INTERVAL 60 DAY)),

    (7, 'Grace Miller', 'grace.miller@lumenhealth.org', '+1 (617) 555-0186',
     'Lumen Health', 'Active',
     DATE_ADD(CURDATE(), INTERVAL 14 DAY),
     '45 Binney Street, Boston, MA',
     'Expansion opportunity: two additional departments interested.',
     DATE_SUB(NOW(), INTERVAL 47 DAY)),

    (8, 'Omar Hassan', 'omar.hassan@atlasfreight.com', '+1 (713) 555-0128',
     'Atlas Freight', 'Pending',
     DATE_SUB(CURDATE(), INTERVAL 10 DAY),
     '1400 Smith Street, Houston, TX',
     'Security questionnaire sent. Follow up on the signed copy.',
     DATE_SUB(NOW(), INTERVAL 33 DAY)),

    (9, 'Emily Chen', 'emily.chen@pixelcraft.design', '+1 (408) 555-0151',
     'Pixelcraft', 'Lead',
     DATE_ADD(CURDATE(), INTERVAL 5 DAY),
     '88 South First Street, San Jose, CA',
     'Small team, interested in the starter plan. Demo booked.',
     DATE_SUB(NOW(), INTERVAL 21 DAY)),

    (10, 'Lucas Silva', 'lucas.silva@northgate-realty.com', '+1 (305) 555-0107',
     'Northgate Realty', 'Active',
     DATE_ADD(CURDATE(), INTERVAL 1 DAY),
     '701 Brickell Avenue, Miami, FL',
     'Onboarding nearly complete. Ask for a testimonial after week two.',
     DATE_SUB(NOW(), INTERVAL 12 DAY)),

    (11, 'Hannah White', 'hannah.white@clearviewlegal.com', '+1 (202) 555-0193',
     'Clearview Legal', 'Pending',
     DATE_ADD(CURDATE(), INTERVAL 21 DAY),
     '1300 I Street NW, Washington, DC',
     'Procurement approval expected by the end of the month.',
     DATE_SUB(NOW(), INTERVAL 5 DAY)),

    (12, 'Noah Patel', 'noah.patel@summitfitness.co', '+1 (720) 555-0162',
     'Summit Fitness', 'Lead',
     NULL,
     '1600 Blake Street, Denver, CO',
     'New enquiry from the website contact form.',
     DATE_SUB(NOW(), INTERVAL 2 DAY));

-- ---------------------------------------------------------------------
-- Sample follow-up timeline entries
-- ---------------------------------------------------------------------
INSERT INTO follow_ups (customer_id, note, next_follow_up_date, created_at)
VALUES
    (1, 'Kickoff call went well. Alice asked for a proposal with onboarding included.',
     DATE_ADD(CURDATE(), INTERVAL 2 DAY), DATE_SUB(NOW(), INTERVAL 12 DAY)),

    (2, 'Left a voicemail and emailed the updated agreement. Waiting on legal.',
     CURDATE(), DATE_SUB(NOW(), INTERVAL 3 DAY)),

    (3, 'Reviewed last quarter usage. Renewal is likely; send the report before Monday.',
     DATE_SUB(CURDATE(), INTERVAL 3 DAY), DATE_SUB(NOW(), INTERVAL 5 DAY)),

    (8, 'Security team sent back two questions about data retention. Answered both.',
     DATE_SUB(CURDATE(), INTERVAL 10 DAY), DATE_SUB(NOW(), INTERVAL 14 DAY)),

    (4, 'Intro call booked from the webinar. Budget review happens next week.',
     DATE_ADD(CURDATE(), INTERVAL 7 DAY), DATE_SUB(NOW(), INTERVAL 8 DAY)),

    (10, 'Onboarding session completed with the operations team. Everyone has access.',
     DATE_ADD(CURDATE(), INTERVAL 1 DAY), DATE_SUB(NOW(), INTERVAL 2 DAY)),

    (5, 'Quarterly check-in by email. Happy with the product, no changes needed.',
     NULL, DATE_SUB(NOW(), INTERVAL 20 DAY));
