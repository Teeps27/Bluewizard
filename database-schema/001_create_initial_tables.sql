-- Bluewizard Database Schema
-- Version: 1.0.0
-- Description: Initial database schema for Bluewizard plumbing service platform

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable PostGIS for location services (optional but recommended for service areas)
-- CREATE EXTENSION IF NOT EXISTS postgis;

-- ============================================================================
-- COMPANIES TABLE
-- ============================================================================
CREATE TABLE companies (
    company_id SERIAL PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    registration_number VARCHAR(100),
    address TEXT NOT NULL,
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(20),
    country VARCHAR(50) DEFAULT 'USA',
    service_areas TEXT[], -- Array of service area names
    business_hours JSONB, -- {"monday": "9:00-17:00", "tuesday": "9:00-17:00", ...}
    timezone VARCHAR(50) DEFAULT 'America/New_York',
    emergency_services_available BOOLEAN DEFAULT false,
    base_service_rate DECIMAL(10, 2),
    warranty_period VARCHAR(50),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_verified BOOLEAN DEFAULT false,
    verification_token VARCHAR(255),
    verification_token_expires TIMESTAMP,
    subscription_plan VARCHAR(50) DEFAULT 'basic',
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'suspended')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP -- Soft delete for GDPR compliance
);

CREATE INDEX idx_companies_email ON companies(email);
CREATE INDEX idx_companies_status ON companies(status);
CREATE INDEX idx_companies_created_at ON companies(created_at);

-- ============================================================================
-- INDIVIDUALS TABLE
-- ============================================================================
CREATE TABLE individuals (
    individual_id SERIAL PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    business_name VARCHAR(255),
    license_number VARCHAR(100),
    years_of_experience INTEGER,
    service_address TEXT NOT NULL,
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(20),
    country VARCHAR(50) DEFAULT 'USA',
    service_areas TEXT[], -- Array of service area names
    working_hours JSONB, -- {"monday": "9:00-17:00", ...}
    timezone VARCHAR(50) DEFAULT 'America/New_York',
    specializations TEXT[], -- Array of specializations
    emergency_available BOOLEAN DEFAULT false,
    base_rate DECIMAL(10, 2),
    hourly_rate DECIMAL(10, 2),
    warranty_period VARCHAR(50),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    is_verified BOOLEAN DEFAULT false,
    verification_token VARCHAR(255),
    verification_token_expires TIMESTAMP,
    insurance_info TEXT,
    certifications TEXT[],
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'suspended')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP -- Soft delete for GDPR compliance
);

CREATE INDEX idx_individuals_email ON individuals(email);
CREATE INDEX idx_individuals_status ON individuals(status);
CREATE INDEX idx_individuals_created_at ON individuals(created_at);

-- ============================================================================
-- TEAM MEMBERS TABLE
-- ============================================================================
CREATE TABLE team_members (
    member_id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(company_id) ON DELETE CASCADE,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    role VARCHAR(50) DEFAULT 'technician',
    skills TEXT[],
    certifications TEXT[],
    license_number VARCHAR(100),
    hire_date DATE,
    availability_schedule JSONB, -- Weekly availability
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_team_members_company ON team_members(company_id);
CREATE INDEX idx_team_members_active ON team_members(is_active);

-- ============================================================================
-- PHONE NUMBERS TABLE
-- ============================================================================
CREATE TABLE phone_numbers (
    phone_id SERIAL PRIMARY KEY,
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    company_id INTEGER REFERENCES companies(company_id) ON DELETE CASCADE,
    individual_id INTEGER REFERENCES individuals(individual_id) ON DELETE CASCADE,
    phone_type VARCHAR(20) DEFAULT 'main' CHECK (phone_type IN ('main', 'forwarded', 'emergency')),
    twilio_sid VARCHAR(100),
    sip_trunk_sid VARCHAR(100),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT phone_owner_check CHECK (
        (company_id IS NOT NULL AND individual_id IS NULL) OR
        (company_id IS NULL AND individual_id IS NOT NULL)
    )
);

CREATE INDEX idx_phone_numbers_number ON phone_numbers(phone_number);
CREATE INDEX idx_phone_numbers_company ON phone_numbers(company_id);
CREATE INDEX idx_phone_numbers_individual ON phone_numbers(individual_id);
CREATE INDEX idx_phone_numbers_active ON phone_numbers(is_active);

-- ============================================================================
-- CUSTOMERS TABLE
-- ============================================================================
CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(20) NOT NULL,
    address TEXT NOT NULL,
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(20),
    country VARCHAR(50) DEFAULT 'USA',
    preferences JSONB, -- Customer preferences
    communication_preferences JSONB, -- {"email": true, "sms": true, "call": true}
    loyalty_status VARCHAR(20) DEFAULT 'new',
    lifetime_value DECIMAL(10, 2) DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_contact TIMESTAMP,
    deleted_at TIMESTAMP, -- Soft delete for GDPR compliance
    gdpr_consent BOOLEAN DEFAULT false,
    gdpr_consent_date TIMESTAMP
);

CREATE INDEX idx_customers_phone ON customers(phone);
CREATE INDEX idx_customers_email ON customers(email);
CREATE INDEX idx_customers_created_at ON customers(created_at);

-- ============================================================================
-- APPOINTMENTS TABLE
-- ============================================================================
CREATE TABLE appointments (
    appointment_id SERIAL PRIMARY KEY,
    confirmation_number VARCHAR(50) UNIQUE NOT NULL,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    company_id INTEGER REFERENCES companies(company_id) ON DELETE CASCADE,
    individual_id INTEGER REFERENCES individuals(individual_id) ON DELETE CASCADE,
    assigned_technician_id INTEGER REFERENCES team_members(member_id) ON DELETE SET NULL,
    service_type VARCHAR(50) NOT NULL,
    job_type VARCHAR(20) DEFAULT 'standard' CHECK (job_type IN ('emergency', 'repairing', 'standard', 'installation', 'maintenance')),
    urgency_level VARCHAR(20) DEFAULT 'standard' CHECK (urgency_level IN ('emergency', 'urgent', 'standard')),
    scheduled_datetime TIMESTAMP NOT NULL,
    estimated_duration INTEGER DEFAULT 60, -- in minutes
    actual_duration INTEGER, -- in minutes
    service_address TEXT NOT NULL,
    job_description TEXT,
    special_instructions TEXT,
    estimated_cost DECIMAL(10, 2),
    actual_cost DECIMAL(10, 2),
    status VARCHAR(20) DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'confirmed', 'in_progress', 'completed', 'cancelled', 'no_show')),
    cancellation_reason TEXT,
    completion_notes TEXT,
    customer_rating INTEGER CHECK (customer_rating >= 1 AND customer_rating <= 5),
    customer_feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    cancelled_at TIMESTAMP,
    CONSTRAINT appointment_owner_check CHECK (
        (company_id IS NOT NULL AND individual_id IS NULL) OR
        (company_id IS NULL AND individual_id IS NOT NULL)
    )
);

CREATE INDEX idx_appointments_customer ON appointments(customer_id);
CREATE INDEX idx_appointments_company ON appointments(company_id);
CREATE INDEX idx_appointments_individual ON appointments(individual_id);
CREATE INDEX idx_appointments_technician ON appointments(assigned_technician_id);
CREATE INDEX idx_appointments_datetime ON appointments(scheduled_datetime);
CREATE INDEX idx_appointments_status ON appointments(status);
CREATE INDEX idx_appointments_confirmation ON appointments(confirmation_number);

-- ============================================================================
-- CALL LOGS TABLE
-- ============================================================================
CREATE TABLE call_logs (
    call_id SERIAL PRIMARY KEY,
    call_sid VARCHAR(100), -- Twilio Call SID
    livekit_room_name VARCHAR(255),
    company_id INTEGER REFERENCES companies(company_id) ON DELETE CASCADE,
    individual_id INTEGER REFERENCES individuals(individual_id) ON DELETE CASCADE,
    customer_id INTEGER REFERENCES customers(customer_id) ON DELETE SET NULL,
    appointment_id INTEGER REFERENCES appointments(appointment_id) ON DELETE SET NULL,
    caller_number VARCHAR(20) NOT NULL,
    called_number VARCHAR(20) NOT NULL,
    call_datetime TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    duration INTEGER DEFAULT 0, -- in seconds
    call_recording_url TEXT,
    transcript TEXT,
    ai_summary TEXT,
    outcome VARCHAR(50), -- scheduled, callback, no_service, information_only, etc.
    customer_sentiment VARCHAR(20), -- positive, neutral, negative
    agent_performance_score INTEGER CHECK (agent_performance_score >= 1 AND agent_performance_score <= 5),
    follow_up_required BOOLEAN DEFAULT false,
    follow_up_notes TEXT,
    call_metadata JSONB, -- Additional metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP, -- For GDPR compliance
    CONSTRAINT call_owner_check CHECK (
        (company_id IS NOT NULL AND individual_id IS NULL) OR
        (company_id IS NULL AND individual_id IS NOT NULL)
    )
);

CREATE INDEX idx_call_logs_company ON call_logs(company_id);
CREATE INDEX idx_call_logs_individual ON call_logs(individual_id);
CREATE INDEX idx_call_logs_customer ON call_logs(customer_id);
CREATE INDEX idx_call_logs_datetime ON call_logs(call_datetime);
CREATE INDEX idx_call_logs_outcome ON call_logs(outcome);

-- ============================================================================
-- PASSWORD RESET TOKENS TABLE
-- ============================================================================
CREATE TABLE password_reset_tokens (
    token_id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    user_type VARCHAR(20) NOT NULL CHECK (user_type IN ('company', 'individual')),
    token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    used BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_reset_tokens_email ON password_reset_tokens(email);
CREATE INDEX idx_reset_tokens_token ON password_reset_tokens(token);

-- ============================================================================
-- AUDIT LOG TABLE (for GDPR compliance and security)
-- ============================================================================
CREATE TABLE audit_logs (
    log_id SERIAL PRIMARY KEY,
    user_type VARCHAR(20), -- company, individual, customer, system
    user_id INTEGER,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50),
    entity_id INTEGER,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_logs_user ON audit_logs(user_type, user_id);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);

-- ============================================================================
-- FUNCTIONS AND TRIGGERS
-- ============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at trigger to all relevant tables
CREATE TRIGGER update_companies_updated_at BEFORE UPDATE ON companies
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_individuals_updated_at BEFORE UPDATE ON individuals
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_team_members_updated_at BEFORE UPDATE ON team_members
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_phone_numbers_updated_at BEFORE UPDATE ON phone_numbers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_customers_updated_at BEFORE UPDATE ON customers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_appointments_updated_at BEFORE UPDATE ON appointments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_call_logs_updated_at BEFORE UPDATE ON call_logs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to generate unique confirmation numbers
CREATE OR REPLACE FUNCTION generate_confirmation_number()
RETURNS VARCHAR AS $$
DECLARE
    new_confirmation VARCHAR;
    done BOOLEAN;
BEGIN
    done := false;
    WHILE NOT done LOOP
        new_confirmation := 'BW' || LPAD(FLOOR(RANDOM() * 999999999)::TEXT, 9, '0');
        done := NOT EXISTS(SELECT 1 FROM appointments WHERE confirmation_number = new_confirmation);
    END LOOP;
    RETURN new_confirmation;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- INITIAL DATA / SEED DATA (Optional)
-- ============================================================================

-- Insert a test company for development
-- INSERT INTO companies (
--     company_name, address, email, password_hash, is_verified
-- ) VALUES (
--     'Test Plumbing Co', '123 Main St, Anytown, USA',
--     'test@testplumbing.com', 'hashed_password_here', true
-- );

COMMENT ON TABLE companies IS 'Stores information about plumbing companies';
COMMENT ON TABLE individuals IS 'Stores information about individual plumbers';
COMMENT ON TABLE team_members IS 'Team members working for companies';
COMMENT ON TABLE phone_numbers IS 'Phone numbers associated with companies/individuals';
COMMENT ON TABLE customers IS 'Customer information';
COMMENT ON TABLE appointments IS 'Scheduled appointments and service calls';
COMMENT ON TABLE call_logs IS 'Logs of all incoming calls handled by AI agent';
COMMENT ON TABLE audit_logs IS 'Audit trail for GDPR compliance and security';
