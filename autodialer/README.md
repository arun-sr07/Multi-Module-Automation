# 📞 Autodialer - AI-Powered Calling System

A Rails web application for automated phone calling using Twilio, with an AI command interface for natural language call initiation.

## Features

- 📱 **Automated Calling**: Bulk call multiple numbers with custom TwiML messages
- 🤖 **AI Command Interface**: Use natural language to initiate calls (e.g., "Make a call to 1800123456")
- 📊 **Call Logs**: Track call history with status (Picked/Failed)
- 🎨 **Modern UI**: Clean Rails interface with Turbo for smooth interactions
- 🗄️ **PostgreSQL**: Robust database for call logging

## Prerequisites

- Ruby 3.4+
- PostgreSQL 12+
- Twilio account ([Sign up here](https://www.twilio.com/try-twilio))
- Node.js (for asset pipeline)

## Installation

1. **Navigate to the directory**
   ```bash
   cd autodialer
   ```

2. **Install dependencies**
   ```bash
   bundle install
   ```

3. **Set up database**
   
   Create a `.env` file in the `autodialer` directory:
   ```env
   # Database (PostgreSQL)
   PGHOST=localhost
   PGPORT=5432
   PGUSER=postgres
   PGPASSWORD=your_postgres_password
   PGDATABASE=autodialer_development
   
   # Twilio
   TWILIO_ACCOUNT_SID=your_twilio_account_sid
   TWILIO_AUTH_TOKEN=your_twilio_auth_token
   TWILIO_FROM_NUMBER=+1800123456
   
   # Alternative naming (also supported)
   # TWILIO_SID=...
   # TWILIO_TOKEN=...
   # TWILIO_NUMBER=...
   ```

4. **Create and migrate database**
   ```bash
   rails db:create
   rails db:migrate
   ```

5. **Start the server**
   ```bash
   rails server
   ```

   Visit `http://localhost:3000`

## Usage

### Dashboard
- Enter phone numbers (one per line)
- Click "Start Calling" to initiate bulk calls

### AI Command Interface
- Navigate to `/ai`
- Type natural language commands like:
  - "Make a call to 1800123456"
  - "Call 1800123456"
- The AI extracts the number and initiates the call

## Project Structure

```
autodialer/
├── app/
│   ├── controllers/
│   │   ├── calls_controller.rb    # Bulk calling logic
│   │   └── ai_controller.rb        # AI command interface
│   ├── models/
│   │   └── call_log.rb             # Call history model
│   └── views/
│       ├── calls/                  # Dashboard views
│       └── ai/                     # AI interface views
├── config/
│   ├── database.yml                # PostgreSQL config
│   └── routes.rb                   # Application routes
├── db/
│   └── migrate/                    # Database migrations
├── Gemfile                         # Ruby dependencies
└── .env                            # Environment variables (not in git)
```

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `PGHOST` | PostgreSQL host | Yes |
| `PGPORT` | PostgreSQL port | Yes (default: 5432) |
| `PGUSER` | PostgreSQL username | Yes |
| `PGPASSWORD` | PostgreSQL password | Yes |
| `PGDATABASE` | Database name | Yes |
| `TWILIO_ACCOUNT_SID` | Twilio Account SID | Yes |
| `TWILIO_AUTH_TOKEN` | Twilio Auth Token | Yes |
| `TWILIO_FROM_NUMBER` | Your Twilio phone number | Yes |

### Twilio Setup

1. Sign up for a Twilio account
2. Get your Account SID and Auth Token from the dashboard
3. Purchase or use a trial phone number
4. Add credentials to `.env`

**Note**: Trial accounts can only call verified numbers. Upgrade for production use.

## Database Schema

### CallLogs
- `phone_number` (string)
- `status` (string) - "Picked" or "Failed"
- `created_at` (timestamp)
- `updated_at` (timestamp)

## Routes

- `GET /` - Dashboard (calls index)
- `POST /calls` - Create bulk calls
- `GET /ai` - AI command interface
- `POST /ai/execute` - Execute AI command

## Development

### Run migrations
```bash
rails db:migrate
```

### Rails console
```bash
rails console
```

### View logs
```bash
tail -f log/development.log
```

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Verify credentials in `.env`
- Check `database.yml` configuration

### Twilio Errors
- Verify API credentials
- Check phone number format (E.164: +1800123456)
- Ensure Twilio number has voice capabilities
- Trial accounts: verify destination numbers

### CSRF Token Errors
- Forms use `form_with` which auto-includes CSRF tokens
- If issues persist, check `application_controller.rb`

## Security Notes

- Never commit `.env` files
- Use environment variables in production
- Rotate Twilio credentials regularly
- Implement rate limiting for production

## License

MIT License - Use responsibly and in compliance with Twilio's Terms of Service.
