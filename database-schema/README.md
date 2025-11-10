# Bluewizard Database Schema

PostgreSQL database schema for the Bluewizard plumbing service platform.

## Overview

The database is designed to support:
- Company and individual plumber management
- Customer information and GDPR compliance
- Appointment scheduling and tracking
- Call logging and recording metadata
- Team member management
- Phone number routing
- Audit logging for security and compliance

## Tables

### Core Tables

1. **companies** - Plumbing companies using the platform
2. **individuals** - Individual plumbers using the platform
3. **team_members** - Employees of companies
4. **phone_numbers** - Phone numbers with Twilio/SIP integration
5. **customers** - Customer information and preferences
6. **appointments** - Scheduled service appointments
7. **call_logs** - Logs of all calls handled by AI agent

### Supporting Tables

8. **password_reset_tokens** - Password reset functionality
9. **audit_logs** - Audit trail for GDPR and security

## Setup

### Prerequisites

- PostgreSQL 14+ installed and running
- `psql` command-line tool available
- Admin access to PostgreSQL

### Linux/Mac Setup

```bash
cd database-schema
chmod +x setup_database.sh
./setup_database.sh
```

### Windows Setup

```powershell
cd database-schema
.\setup_database.ps1
```

### Custom Configuration

You can customize the database settings:

**Linux/Mac:**
```bash
DB_NAME=mydb DB_USER=myuser DB_PASSWORD=mypass ./setup_database.sh
```

**Windows:**
```powershell
.\setup_database.ps1 -DbName mydb -DbUser myuser -DbPassword mypass
```

### Docker Setup

If using the docker-compose.yml in the project root:

```bash
docker-compose up -d postgres
docker-compose exec postgres psql -U bluewizard -d bluewizard -f /path/to/001_create_initial_tables.sql
```

## Schema Design

### Key Features

1. **Multi-tenancy**: Supports both companies and individuals with separate tables
2. **Soft Deletes**: Uses `deleted_at` timestamps for GDPR compliance
3. **GDPR Compliance**:
   - Soft deletes for data retention
   - Audit logging for all changes
   - Customer consent tracking
   - Data portability support

4. **Timestamps**: All tables have `created_at` and `updated_at` with automatic triggers
5. **Indexes**: Optimized indexes for common queries
6. **Constraints**: Foreign keys and check constraints for data integrity

### Relationships

```
companies 1--* team_members
companies 1--* phone_numbers
companies 1--* appointments
companies 1--* call_logs

individuals 1--* phone_numbers
individuals 1--* appointments
individuals 1--* call_logs

customers 1--* appointments
customers 1--* call_logs

appointments *--1 customers
appointments *--1 team_members (assigned technician)
```

## Phone Number Routing

Each phone number is linked to either a company or individual through the `phone_numbers` table. This enables:

1. Twilio SIP trunk configuration per plumber
2. Dynamic routing of incoming calls
3. Support for multiple numbers per plumber
4. Number type classification (main, forwarded, emergency)

## Call Flow Data Model

1. **Incoming Call** → Twilio SIP trunk → Livekit
2. **Livekit** → Agent queries `phone_numbers` table to find owner
3. **Agent** → Loads company/individual info for personalized greeting
4. **Agent** → Collects customer info and creates/updates `customers` record
5. **Agent** → Checks availability and creates `appointments` record
6. **Agent** → Saves call details to `call_logs` table

## GDPR Compliance Features

### Data Minimization
- Only collect necessary customer information
- Optional fields for non-essential data

### Right to be Forgotten
- Soft delete implementation with `deleted_at` timestamp
- Customer data can be anonymized or hard-deleted

### Audit Trail
- `audit_logs` table tracks all data access and modifications
- Includes IP address and user agent for security

### Consent Management
- `gdpr_consent` and `gdpr_consent_date` fields in customers table
- Communication preferences tracked

### Data Portability
- Structured data format allows easy export
- JSON fields for flexible data storage

## Indexes

Key indexes for performance:

- Phone number lookups (for call routing)
- Email lookups (for authentication)
- Appointment date/time (for scheduling)
- Customer phone/email (for duplicate detection)
- Status fields (for filtering)

## Functions and Triggers

### update_updated_at_column()
Automatically updates the `updated_at` timestamp on any table update.

### generate_confirmation_number()
Generates unique confirmation numbers for appointments (format: BWxxxxxxxxx).

## Backup and Restore

### Backup

```bash
pg_dump -U bluewizard -d bluewizard > backup.sql
```

### Restore

```bash
psql -U bluewizard -d bluewizard < backup.sql
```

### Scheduled Backups

Consider setting up automated backups using:
- PostgreSQL `pg_cron` extension
- System cron jobs
- Cloud backup services (AWS RDS automated backups, etc.)

## Migrations

Migrations are numbered sequentially:
- `001_create_initial_tables.sql` - Initial schema
- Future migrations: `002_*.sql`, `003_*.sql`, etc.

To add a new migration:
1. Create a new SQL file with the next number
2. Run the setup script to apply all migrations
3. Document changes in migration comments

## Security Considerations

1. **Password Storage**: Passwords are stored as bcrypt hashes
2. **SQL Injection**: Use parameterized queries in application code
3. **Access Control**: Use PostgreSQL roles and row-level security
4. **Encryption**: Enable SSL/TLS for database connections
5. **Audit Logging**: All sensitive operations are logged

## Performance Tuning

### Recommended PostgreSQL Settings

```sql
-- Increase shared buffers
shared_buffers = 256MB

-- Increase work memory
work_mem = 10MB

-- Enable query planning
effective_cache_size = 1GB

-- Connection pooling
max_connections = 100
```

### Query Optimization

- Use `EXPLAIN ANALYZE` to identify slow queries
- Add indexes for frequently filtered columns
- Use materialized views for complex analytics
- Consider partitioning for large tables (call_logs, audit_logs)

## Monitoring

Recommended monitoring:
- Query performance (pg_stat_statements)
- Connection count
- Database size
- Table bloat
- Slow queries
- Replication lag (if using replicas)

## Support

For database issues:
- Check PostgreSQL logs
- Review slow query log
- Monitor disk space
- Verify backup integrity

## License

MIT License - see project LICENSE file
