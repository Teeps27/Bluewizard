# Bluewizard Livekit Voice Agent

AI-powered voice agent for handling plumbing service calls using Livekit and OpenAI.

## Features

- Real-time voice conversation handling
- Dynamic prompt loading based on company/individual information
- Availability checking via N8N workflows
- Customer detail capture and appointment scheduling
- Call recording storage in AWS S3
- PostgreSQL integration for data persistence
- GDPR compliant data handling

## Prerequisites

- Python 3.11+
- `uv` package manager
- PostgreSQL database
- Livekit Cloud account
- OpenAI API key
- N8N instance (for workflows)
- AWS S3 bucket (for call recordings)
- Twilio account (for phone numbers)

## Installation

1. **Install dependencies using uv:**

```bash
cd livekit-agent
export PATH="$HOME/.local/bin:$PATH"
uv sync
```

2. **Set up environment variables:**

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:
- Livekit URL, API key, and secret
- OpenAI API key
- Database connection string
- N8N webhook URLs
- AWS S3 credentials
- Twilio credentials

## Configuration

### Environment Variables

See `.env.example` for all required configuration variables.

### Prompt Customization

The agent prompt is defined in `prompt.md`. It supports dynamic variables:
- `{company_name}` - Company or individual name
- `{service_areas}` - Service coverage areas
- `{business_hours}` - Operating hours
- `{emergency_available}` - Emergency service availability

## Running the Agent

### Development Mode

```bash
export PATH="$HOME/.local/bin:$PATH"
uv run python main.py
```

### Production Mode

```bash
export PATH="$HOME/.local/bin:$PATH"
uv run python agent.py
```

## Architecture

### Components

1. **agent.py** - Main voice agent implementation
2. **config.py** - Configuration management
3. **database.py** - PostgreSQL database interactions
4. **tools.py** - N8N webhook integrations (functions for the agent)
5. **storage.py** - AWS S3 call recording storage
6. **prompt.md** - Agent conversation prompt template

### Call Flow

1. Incoming call connects via Twilio SIP trunk
2. Livekit routes call to agent based on dispatch rules
3. Agent loads company/individual info from database
4. Agent greets customer with company name
5. Agent collects customer information
6. Agent checks availability via N8N workflow
7. Agent presents available slots
8. Customer selects appointment time
9. Agent saves details via N8N workflow
10. Agent confirms appointment
11. Call ends and recording is saved to S3

### Database Integration

The agent queries PostgreSQL for:
- Company information by phone number
- Individual plumber information
- Call log creation
- Customer lookup

### N8N Webhooks

The agent calls these N8N workflows:
- **check-availability** - Returns available appointment slots
- **save-customer-details** - Saves customer info and creates appointment

### Functions Available to Agent

1. **check_availability** - Check plumber availability for scheduling
2. **save_customer_details** - Save customer information and create appointment
3. **end_call** - Properly terminate the call

## Testing

### Unit Tests

```bash
uv run pytest tests/
```

### Manual Testing

1. Set up a test phone number in Twilio
2. Configure SIP trunk to point to your Livekit instance
3. Call the test number
4. Verify the agent responds correctly

## Monitoring

Logs are written to stdout/stderr with the following format:

```
%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

Set `LOG_LEVEL` in `.env` to control verbosity (DEBUG, INFO, WARNING, ERROR).

## Security

- All API keys stored in environment variables
- Database credentials managed securely
- Call recordings encrypted in S3
- GDPR compliant data handling
- No sensitive data logged

## Scaling

The agent is designed to scale horizontally:
- Each agent instance handles one concurrent call
- Multiple agents can run in parallel
- Livekit handles load balancing and routing

## Troubleshooting

### Agent won't start

- Check all environment variables are set correctly
- Verify database connection
- Ensure Livekit credentials are valid

### Calls not connecting

- Verify Twilio SIP trunk configuration
- Check Livekit dispatch rules
- Ensure phone number is registered in database

### Functions not working

- Verify N8N webhooks are accessible
- Check N8N workflow is activated
- Review N8N logs for errors

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: https://github.com/yourorg/bluewizard
- Email: support@bluewizard.com
