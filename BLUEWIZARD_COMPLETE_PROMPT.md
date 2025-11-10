# Bluewizard - Calling engine for plumbers

## Overview

Bluewizard is an AI-powered calling engine designed specifically for plumbing businesses. It automates customer intake, scheduling, and appointment management through intelligent voice interactions. The system handles inbound calls, collects customer information, checks availability, and books appointments seamlessly while maintaining detailed records and analytics for business optimization.

## Stack

* Livekit cloud for real-time voice, SIP, rooms, participants, agents, etc.
* Twilio for phone number and Elastic Sip configuration
* Python as a programming language
* `uv` for creating venv, installing dependencies, and running python
* Postgres database (self hosted)
* N8N for workflow automations and tools for agent(s) (self hosted)

---

## Workflow

### Onboarding

#### Company Onboarding

**Required Information:**
- Company name
- Business registration number
- Primary contact person details:
  - Full name
  - Email address
  - Phone number
  - Job title/role
- Business address (physical location)
- Service areas (geographical coverage)
- Business hours and timezone
- Number of team members
- Service types offered (emergency, residential, commercial, etc.)
- Pricing structure preferences
- Payment methods accepted
- Insurance and licensing information
- Preferred appointment duration slots
- Special requirements or notes
- Company logo and branding assets
- Emergency contact procedures
- After-hours availability
- Service specializations (leak detection, drain cleaning, fixture installation, etc.)
- Fleet size and equipment inventory
- Customer service policies
- Quality assurance standards

**Onboarding Flow:**
1. Company registration form submission
2. Business verification and documentation review
3. Email verification via `send_verification_email` workflow
4. Account activation and initial setup wizard
5. Phone number provisioning through Twilio
6. SIP trunk configuration for the company
7. AI agent customization with company-specific prompts
8. Team member addition and role assignment
9. Service area mapping and coverage zones
10. Pricing and service catalog setup
11. Integration testing with sample calls
12. Staff training and system walkthrough
13. Go-live confirmation and monitoring setup

#### Individual Onboarding

**Required Information:**
- Individual plumber details:
  - Full name
  - Email address
  - Phone number
  - Professional license number
  - Years of experience
- Business operating name (if different from personal name)
- Service address/base location
- Service areas and travel radius
- Working hours and availability
- Service specializations
- Hourly rates or service pricing
- Emergency service availability
- Insurance coverage details
- Preferred communication methods
- Calendar integration preferences
- Professional certifications
- Tools and equipment owned
- Vehicle information
- Banking details for payments
- Tax identification number
- Portfolio of previous work
- Customer references
- Preferred job types and sizes

**Onboarding Flow:**
1. Individual registration form submission
2. License and insurance verification
3. Background check and certification validation
4. Email verification via `send_verification_email` workflow
5. Account activation and profile setup
6. Dedicated phone number assignment
7. Personal SIP trunk configuration
8. AI agent personalization with individual branding
9. Availability calendar setup and synchronization
10. Service pricing and catalog configuration
11. Payment processing setup
12. Test call simulation and quality check
13. Marketing profile creation
14. Account activation confirmation

### Dashboard

#### Company Dashboard Features

**Call Management:**
- Real-time call monitoring and status display
- Live call queue with wait times and priority levels
- Call history with comprehensive search and filter options
- Call recordings playback with timestamp navigation
- AI-generated call summaries and key insights
- Call analytics including conversion rates and call outcomes
- Missed call alerts and automatic follow-up triggers
- Multi-line call handling and distribution
- Call routing rules and escalation procedures
- Integration with CRM systems
- Call quality monitoring and scoring
- Performance benchmarking against industry standards

**Customer Management:**
- Comprehensive customer database with contact information
- Customer interaction timeline and communication history
- Job history and service records with photos and notes
- Customer preferences and service requirements
- Appointment scheduling calendar with drag-and-drop functionality
- Customer feedback and satisfaction ratings
- Loyalty program management and rewards tracking
- Customer segmentation and targeting tools
- Automated follow-up reminders and notifications
- Customer lifetime value calculations
- Service agreement tracking and renewals
- Billing and payment history

**Team Management:**
- Team member profiles with skills and certifications
- Individual performance metrics and KPIs
- Real-time location tracking and route optimization
- Schedule management with availability settings
- Task assignment and workload distribution
- Role-based access control with permission levels
- Team communication and collaboration tools
- Training module assignments and progress tracking
- Performance reviews and goal setting
- Capacity planning and resource allocation
- Commission and incentive tracking
- Equipment and vehicle assignment

**Business Analytics:**
- Call volume trends with hourly, daily, and seasonal patterns
- Conversion rates from calls to appointments to completed jobs
- Revenue tracking and forecasting with trend analysis
- Service area performance analysis and expansion opportunities
- Customer acquisition cost and lifetime value metrics
- Peak hours identification and staffing optimization
- Customer satisfaction trends and improvement areas
- Market analysis and competitive positioning
- Financial reporting with profit and loss statements
- Inventory management and supply chain analytics
- Operational efficiency metrics and bottleneck identification

**Settings & Configuration:**
- Company profile management with branding customization
- Phone number and SIP trunk settings
- AI agent prompt customization and personality settings
- Automated workflow configuration and triggers
- Integration settings for calendar, CRM, and accounting systems
- Notification preferences for different event types
- GDPR compliance tools and data retention policies
- Security settings and access controls
- Backup and disaster recovery configurations
- API access management and third-party integrations
- Custom reporting and dashboard configurations

#### Individual Dashboard Features

**Personal Call Center:**
- Incoming call notifications with caller information
- Comprehensive call history with customer details
- Missed call alerts with automatic callback scheduling
- Voicemail integration with transcription services
- Call forwarding options for different scenarios
- Do-not-disturb settings and availability status
- Call screening and filtering options
- Personal greeting and hold message customization
- Call recording management and storage
- Emergency call prioritization and routing

**Schedule Management:**
- Personal availability calendar with time slot customization
- Appointment booking interface with customer details
- Schedule conflicts detection and resolution
- Buffer time settings between appointments
- Travel time calculation and route optimization
- Recurring appointment setup and management
- Schedule sharing with family or partners
- Vacation and time-off management
- Emergency availability override options
- Integration with personal calendar applications

**Customer Relations:**
- Personal customer contact database
- Service history tracking with job details and photos
- Customer notes and preferences management
- Repeat customer identification and special handling
- Rating and feedback collection system
- Customer referral tracking and rewards
- Follow-up reminder system
- Special occasion tracking (birthdays, anniversaries)
- Communication preference management
- Customer testimonial collection

**Financial Tracking:**
- Income tracking from completed appointments
- Service pricing management with dynamic adjustments
- Payment status monitoring and collection tools
- Invoice generation and automated billing
- Expense tracking and categorization
- Tax reporting and documentation
- Profit margin analysis by service type
- Payment method preferences and processing
- Financial goal setting and progress tracking
- Banking integration and automatic reconciliation

**Performance Insights:**
- Personal call statistics and conversion rates
- Booking efficiency and response time metrics
- Customer satisfaction scores and feedback analysis
- Time management analytics and productivity insights
- Service quality metrics and improvement areas
- Growth trends and business development opportunities
- Competitive analysis and market positioning
- Skills assessment and training recommendations
- Goal achievement tracking and milestone celebrations
- Performance benchmarking against industry standards

**Account Settings:**
- Profile information updates with photo and bio
- Service area modifications with coverage maps
- Pricing adjustments and promotional offerings
- Availability preferences and working hours
- Communication settings and notification preferences
- Privacy and security options with data controls
- Integration management for third-party tools
- Backup and data export options
- Account deletion and data portability
- Support ticket creation and tracking

---

## Architecture

### Bluewizard landing page and Dashboard
* Use Next.js App Router
* Responsive design optimized for desktop and mobile devices
* SEO optimization for local search visibility
* Multi-language support for diverse markets
* Accessibility compliance (WCAG 2.1 AA)
* Progressive Web App (PWA) capabilities
* Real-time data synchronization
* Offline functionality for critical operations

### Livekit setup
* Livekit cloud for scalable real-time communication
* Global edge network for low-latency connections
* Automatic failover and redundancy
* Load balancing across multiple regions
* Quality monitoring and adaptive bitrate
* Recording and storage capabilities
* Analytics and usage tracking

### Twilio integration
* Create separate elastic SIP inbound trunk for each company or individual
* Assign new or forwarded phone numbers with the appropriate trunk
* Geo-redundant phone number provisioning
* Advanced call routing and load balancing
* International calling capabilities
* SMS integration for appointment confirmations
* Call analytics and quality monitoring
* Fraud detection and prevention
* Compliance with telecommunications regulations

### Inbound trunk and dispatch rule configuration
* For each company/individual register relevant inbound trunks and dispatch rules
* Dynamic routing based on business hours and availability
* Priority routing for emergency calls
* Geographic routing for local service optimization
* Skills-based routing for specialized services
* Queue management with callback options
* Overflow routing to backup numbers
* Call recording and compliance requirements

### Livekit voice agent
* Prompt stored in prompt.md and should be dynamic based on context
* Environment configuration through .env file
* Agent must know which number is called and load relevant company information from Postgres
* Multi-language support with automatic language detection
* Emotional intelligence and tone adaptation
* Context awareness across multiple interactions
* Learning and improvement from previous conversations

**Call flow:**
  * Greet the customer by mentioning the company name and current time
  * Verify caller identity and pull up customer history if available
  * Ask for customer name, phone number, address, details regarding required plumbing job (job-details), preferred time for visit
  * Save customer information in memory variables with data validation
  * Check availability of individuals/team members using n8n function `check-availability`
  * Present available slots nearest to customer's preferred time
  * Handle scheduling conflicts and provide alternatives
  * Confirm appointment details including date, time, service type, and cost estimate
  * Save complete customer details using n8n function `save-customer-details`
  * Provide appointment confirmation number and next steps
  * Offer additional services or maintenance tips
  * End call gracefully with professional closing

* End-call function to properly terminate the conversation
* Save call recording in AWS S3 bucket with proper naming convention
* Update relevant call-log with duration, transcript, call-recording-url, AI generated call summary
* Trigger follow-up workflows and notifications
* Note: all functions called through secure HTTP webhooks with authentication

### N8N and N8N workflows
* Install N8N (self hosted) with proper security configurations
* Create a workflow and name it `Bluewizard`
* Implement error handling and retry mechanisms
* Set up monitoring and alerting for workflow failures
* Create the following flows in `Bluewizard`
* Maintain audit logs for all workflow executions
* Create .env file in n8n root directory with all required credentials

#### send_verification_email
* Sends professional verification link to company/individual email
* Customizable email templates with company branding
* Multi-language support for email content
* Tracking of email delivery and open rates
* Automated follow-up for unverified accounts
* Security measures to prevent spam and abuse
* Integration with email reputation services
* GDPR compliant unsubscribe mechanisms
* The link confirms account creation and redirects to appropriate dashboard
* Email analytics and engagement tracking

#### check-availability
* Uses customer's provided time and date preferences
* Queries team member schedules and availability
* Considers travel time between appointments
* Factors in service duration estimates
* Handles emergency prioritization
* Provides exact or closest available slots
* Supports recurring appointment scheduling
* Integrates with external calendar systems
* Returns formatted availability response with multiple options
* Includes pricing and service details for each slot

#### save-customer-details
* Comprehensive data validation and sanitization
* Saves `name`, `phone-number`, `address`, `job-details`, `selected-date-and-time`
* Stores additional metadata like call source and agent performance
* Creates customer profile if first-time caller
* Updates existing customer records with new information
* Triggers automated confirmation emails and SMS
* Initiates pre-appointment preparation workflows
* Updates inventory and resource allocation
* Sends outcome response indicating success/failure with detailed error messages
* Maintains data integrity and audit trails

### Postgres
* Install PostgreSQL with high availability configuration
* Implement database clustering for redundancy
* Set up automated backups with point-in-time recovery
* Create comprehensive database schema with proper indexing
* Implement row-level security and access controls

**Database Tables:**

**Companies Table:**
- company_id, company_name, registration_number, contact_person
- address, service_areas, business_hours, timezone
- created_at, updated_at, status, subscription_plan

**Individuals Table:**
- individual_id, full_name, email, phone, license_number
- business_name, service_address, working_hours, specializations
- pricing_structure, insurance_info, created_at, updated_at

**Team Members Table:**
- member_id, company_id, name, role, skills, certifications
- contact_info, availability_schedule, performance_metrics
- hire_date, status, equipment_assigned

**Customers Table:**
- customer_id, name, phone, email, address, preferences
- service_history, loyalty_status, communication_preferences
- created_at, last_contact, lifetime_value

**Appointments Table:**
- appointment_id, customer_id, company_id, service_type
- scheduled_datetime, duration, status, assigned_technician
- service_address, special_instructions, estimated_cost

**Call Logs Table:**
- call_id, customer_id, company_id, call_datetime, duration
- call_recording_url, transcript, ai_summary, outcome
- caller_number, agent_performance_score, follow_up_required

**Service Categories Table:**
- category_id, name, description, base_pricing, duration_estimate
- required_skills, equipment_needed, seasonal_demand

**Invoices and Payments Table:**
- invoice_id, customer_id, appointment_id, amount, status
- payment_method, payment_date, tax_amount, discount_applied

## Critical Instructions
* All components of this project must be:
 * **Secure**: Implement end-to-end encryption, secure authentication, regular security audits, penetration testing, and compliance with industry standards
 * **Scalable**: Design for horizontal scaling, microservices architecture, load balancing, caching strategies, and database optimization
 * **GDPR Compliant**: Data minimization, consent management, right to deletion, data portability, privacy by design, and regular compliance audits
 * **Monitoring Enabled**: Real-time monitoring, alerting, logging, performance tracking, error tracking, uptime monitoring, and business intelligence

**Additional Security Measures:**
- Multi-factor authentication for all user accounts
- Regular security updates and patch management
- Intrusion detection and prevention systems
- Data encryption at rest and in transit
- Secure API design with rate limiting
- Regular vulnerability assessments
- Incident response procedures
- Employee security training

**Scalability Considerations:**
- Containerized deployment with Kubernetes
- Auto-scaling based on demand
- Content delivery network (CDN) integration
- Database sharding and read replicas
- Message queuing for asynchronous processing
- Microservices architecture with API gateways
- Performance optimization and caching strategies

**GDPR Compliance Framework:**
- Privacy impact assessments
- Data processing agreements
- Cookie consent management
- Data subject access requests handling
- Breach notification procedures
- Privacy policy maintenance
- Regular compliance training
- Third-party vendor compliance verification

**Monitoring and Analytics:**
- Application performance monitoring (APM)
- Infrastructure monitoring and alerting
- Business metrics and KPIs tracking
- User behavior analytics
- Error tracking and debugging tools
- Uptime monitoring and SLA tracking
- Cost optimization and resource usage analytics
- Predictive maintenance and capacity planning