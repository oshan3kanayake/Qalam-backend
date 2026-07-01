-- src/assets/sql/schema.sql

-- PostgreSQL Database Schema for Masjid Mahalla Management System (MMMS)
-- Multi-Tenancy: All core tables include a `branch_id` (tenant_id)
-- RBAC: Handled via users, roles, and user_roles tables

-- Enable UUID extension for secure primary keys
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ==========================================
-- COMMON / BASE SETTINGS
-- ==========================================
CREATE TABLE masjid_branches (
    branch_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    contact_email VARCHAR(150),
    contact_phone VARCHAR(20),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- M1: Identity & Access
-- ==========================================
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    address TEXT,
    contact_no VARCHAR(20),
    marital_status VARCHAR(50),
    occupation VARCHAR(100),
    -- Privacy controls: determines if profile details are visible to other members
    is_profile_public BOOLEAN DEFAULT false, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE roles (
    role_id SERIAL PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL -- System Admin, Imam, Finance Officer, Teacher, Volunteer, Member
);

-- Pre-populate roles
INSERT INTO roles (role_name) VALUES 
('System Admin'), ('Imam'), ('Finance Officer'), ('Teacher'), ('Volunteer'), ('Member');

CREATE TABLE user_roles (
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    role_id INTEGER REFERENCES roles(role_id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, role_id)
);

CREATE TABLE households (
    household_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    primary_contact_id UUID REFERENCES users(user_id) DEFERRABLE INITIALLY DEFERRED,
    address TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE household_members (
    household_id UUID REFERENCES households(household_id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    relationship VARCHAR(50) NOT NULL, -- e.g., Head, Spouse, Child, Dependent
    PRIMARY KEY (household_id, user_id)
);

CREATE TABLE attendance (
    attendance_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
    event_type VARCHAR(50) NOT NULL, -- Jumu'ah, Tarawih, Class, Event
    reference_id UUID, -- ID for the specific event/class
    check_in_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'present'
);

-- ==========================================
-- M2: Prayer & Events
-- ==========================================
CREATE TABLE prayer_times (
    prayer_time_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    prayer_date DATE NOT NULL,
    fajr TIME NOT NULL,
    dhuhr TIME NOT NULL,
    asr TIME NOT NULL,
    maghrib TIME NOT NULL,
    isha TIME NOT NULL,
    calculation_method VARCHAR(50), -- e.g., ISNA, MWL
    UNIQUE (branch_id, prayer_date)
);

CREATE TABLE events (
    event_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    event_category VARCHAR(50) NOT NULL, -- Lecture, Nikah, Janazah, Workshop
    start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE NOT NULL,
    location VARCHAR(200),
    rsvp_required BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE event_rsvps (
    rsvp_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_id UUID NOT NULL REFERENCES events(event_id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    status VARCHAR(20) DEFAULT 'attending', -- attending, maybe, declined
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (event_id, user_id)
);

CREATE TABLE facilities (
    facility_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    capacity INTEGER,
    facility_type VARCHAR(50) -- Hall, Classroom, Kitchen
);

CREATE TABLE facility_bookings (
    booking_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    facility_id UUID NOT NULL REFERENCES facilities(facility_id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE NOT NULL,
    purpose TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending', -- pending, approved, rejected
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- M3: Finance
-- ==========================================
CREATE TABLE donation_campaigns (
    campaign_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    goal_amount DECIMAL(15,2),
    start_date DATE,
    end_date DATE,
    is_active BOOLEAN DEFAULT true
);

CREATE TABLE donations (
    donation_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(user_id) ON DELETE SET NULL, -- Null if anonymous
    campaign_id UUID REFERENCES donation_campaigns(campaign_id) ON DELETE SET NULL,
    amount DECIMAL(15,2) NOT NULL,
    payment_method VARCHAR(50) NOT NULL, -- Card, Bank Transfer, Mobile Wallet
    is_recurring BOOLEAN DEFAULT false,
    frequency VARCHAR(20), -- Monthly, Weekly
    status VARCHAR(20) DEFAULT 'completed', -- pending, completed, failed
    transaction_reference VARCHAR(255), -- Encrypted reference/token
    transaction_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE zakat_collections (
    zakat_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
    nisab_year INTEGER NOT NULL,
    calculated_amount DECIMAL(15,2),
    collected_amount DECIMAL(15,2) NOT NULL,
    payment_method VARCHAR(50),
    collection_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE zakat_distributions (
    distribution_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    recipient_name VARCHAR(150) NOT NULL,
    asnaf_category VARCHAR(50) NOT NULL, -- Fakir, Miskin, Amil, Mu'allaf, Riqab, Gharimin, Fisabilillah, Ibnus Sabil
    amount DECIMAL(15,2) NOT NULL,
    distribution_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE waqf_assets (
    waqf_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    donor_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
    asset_type VARCHAR(100) NOT NULL, -- Real Estate, Cash, Equipment
    description TEXT,
    estimated_value DECIMAL(15,2),
    date_registered DATE DEFAULT CURRENT_DATE
);

CREATE TABLE financial_transactions (
    transaction_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    transaction_type VARCHAR(20) NOT NULL, -- Inflow, Outflow
    category VARCHAR(50) NOT NULL, -- Utilities, Maintenance, Subscriptions, General Income
    amount DECIMAL(15,2) NOT NULL,
    description TEXT,
    recorded_by UUID REFERENCES users(user_id) ON DELETE SET NULL,
    transaction_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- M4: Education (Madrasah)
-- ==========================================
CREATE TABLE teachers (
    teacher_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    qualifications TEXT,
    join_date DATE
);

CREATE TABLE classes (
    class_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    teacher_id UUID REFERENCES teachers(teacher_id) ON DELETE SET NULL,
    class_name VARCHAR(100) NOT NULL,
    subject VARCHAR(100), -- Hifz, Tajweed, Fiqh, Seerah
    schedule_info TEXT -- e.g., "Mon-Wed 5PM-7PM"
);

CREATE TABLE students (
    student_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    parent_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    class_id UUID REFERENCES classes(class_id) ON DELETE SET NULL,
    enrollment_date DATE DEFAULT CURRENT_DATE,
    hifz_progress TEXT, -- e.g., Juz 1-5 completed
    tajweed_grade VARCHAR(10)
);

-- ==========================================
-- M5: Communication
-- ==========================================
CREATE TABLE announcements (
    announcement_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    author_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
    title VARCHAR(200) NOT NULL,
    -- Multi-language support
    body_en TEXT,
    body_ar TEXT,
    body_ur TEXT,
    is_pinned BOOLEAN DEFAULT false,
    is_urgent BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE
);

CREATE TABLE notices (
    notice_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    submitter_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
    notice_type VARCHAR(50) NOT NULL, -- Job, Lost & Found, Request
    content TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending', -- pending, approved, rejected
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- M6: Welfare & Social Services
-- ==========================================
CREATE TABLE welfare_applications (
    application_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    applicant_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    aid_type VARCHAR(50) NOT NULL, -- Financial, Food, Medical
    description TEXT NOT NULL,
    status VARCHAR(50) DEFAULT 'pending', -- pending, reviewing, approved, rejected
    applied_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    resolution_notes TEXT
);

CREATE TABLE volunteers (
    volunteer_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    skills TEXT,
    availability TEXT
);

CREATE TABLE volunteer_logs (
    log_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    volunteer_id UUID NOT NULL REFERENCES volunteers(volunteer_id) ON DELETE CASCADE,
    event_id UUID REFERENCES events(event_id) ON DELETE SET NULL,
    hours_contributed DECIMAL(5,2) NOT NULL,
    task_description TEXT,
    is_verified BOOLEAN DEFAULT false,
    log_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE service_logs (
    service_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    branch_id UUID NOT NULL REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    service_type VARCHAR(50) NOT NULL, -- Janazah, Nikah, Counseling
    primary_person_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
    details TEXT,
    service_date TIMESTAMP WITH TIME ZONE,
    recorded_by UUID REFERENCES users(user_id) ON DELETE SET NULL
);
