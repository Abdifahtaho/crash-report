# 🚗 Crash Report Management System

A comprehensive web-based system for managing traffic accident reports, built with Django REST Framework and React.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11-blue.svg)
![Django](https://img.shields.io/badge/django-4.2.7-green.svg)
![React](https://img.shields.io/badge/react-18.2.0-blue.svg)

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Screenshots](#screenshots)
- [Installation](#installation)
- [Deployment](#deployment)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

### Core Functionality
- 📝 **Crash Report Management** - Create, edit, and manage detailed accident reports
- 👥 **User Authentication** - Secure login with role-based access control
- 📊 **Analytics Dashboard** - Real-time statistics and data visualization
- 💬 **AI Chatbot** - Intelligent assistant for system help and guidance
- 📤 **Export Functionality** - Export reports to Excel and CSV formats
- 📄 **PDF Generation** - Generate professional PDF reports
- 🔍 **Advanced Search** - Filter and search reports by multiple criteria
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile devices

### User Roles
- **Police Officers** - Create and submit crash reports
- **Supervisors** - Review and approve reports
- **Administrators** - Full system access and user management
- **Insurance Agents** - View relevant reports

### Report Features
- Detailed vehicle information (2 vehicles)
- Driver and passenger details
- Injury tracking (fatal, serious, minor)
- Environmental conditions
- Location data with landmarks
- Photo attachments
- Status tracking (Draft, Submitted, Under Review, Approved, Rejected)
- Priority levels (Low, Medium, High, Urgent)

## 🛠️ Tech Stack

### Backend
- **Framework**: Django 4.2.7
- **API**: Django REST Framework 3.14.0
- **Database**: PostgreSQL / MySQL / SQLite
- **Authentication**: JWT tokens
- **File Processing**: Pillow, ReportLab, OpenPyXL
- **Task Queue**: Celery + Redis
- **Server**: Gunicorn + Whitenoise

### Frontend
- **Framework**: React 18.2.0
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **Routing**: React Router
- **Charts**: Recharts
- **Notifications**: React Toastify
- **Forms**: React Hook Form

### DevOps
- **Deployment**: Railway / PythonAnywhere
- **Version Control**: Git / GitHub
- **Monitoring**: Sentry
- **CI/CD**: GitHub Actions (optional)

## 📸 Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Crash Report Form
![Report Form](screenshots/report-form.png)

### Analytics
![Analytics](screenshots/analytics.png)

### Chatbot
![Chatbot](screenshots/chatbot.png)

## 🚀 Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL (recommended) or MySQL
- Git

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Abdifahtaho/crash-report.git
   cd crash-report
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Mac/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Create `.env` file in project root:
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   DATABASE_URL=postgresql://user:password@localhost/crash_reports
   ALLOWED_HOSTS=localhost,127.0.0.1
   CORS_ALLOWED_ORIGINS=http://localhost:3000
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

8. **Run development server**
   ```bash
   python manage.py runserver
   ```

   Backend will be available at: `http://localhost:8000`

### Frontend Setup

1. **Navigate to client directory**
   ```bash
   cd client
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment**
   
   Create `.env` file in `client` directory:
   ```env
   REACT_APP_API_URL=http://localhost:8000
   ```

4. **Run development server**
   ```bash
   npm start
   ```

   Frontend will be available at: `http://localhost:3000`

## 🌐 Deployment

### Deploy to Railway

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Ready for deployment"
   git push origin main
   ```

2. **Deploy on Railway**
   - Go to [Railway.app](https://railway.app)
   - Create new project from GitHub repo
   - Add PostgreSQL database
   - Set environment variables
   - Deploy!

   See [Railway Deployment Guide](docs/railway-deployment.md) for detailed instructions.

### Deploy to PythonAnywhere

1. **Upload code**
   ```bash
   # On PythonAnywhere bash console
   git clone https://github.com/Abdifahtaho/crash-report.git
   cd crash-report
   ```

2. **Setup virtual environment**
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure WSGI and static files**

   See [PythonAnywhere Deployment Guide](docs/pythonanywhere-deployment.md) for detailed instructions.

## 📖 Usage

### Creating a Crash Report

1. Login with your credentials
2. Click "New Report" button
3. Fill in all required fields:
   - Date, time, and location
   - Vehicle information
   - Driver details
   - Injury information
   - Environmental conditions
4. Upload photos (optional)
5. Save as draft or submit for review

### Using the Chatbot

1. Click the chatbot icon in the bottom-right corner
2. Ask questions like:
   - "How do I create a crash report?"
   - "What are the priority levels?"
   - "Show me report CR-20251122-0001"
3. The chatbot will provide helpful responses and suggestions

### Exporting Reports

1. Go to Reports page or Analytics dashboard
2. Click "Export" button
3. Choose format (Excel or CSV)
4. File will download automatically

### Generating PDF

1. Open a crash report
2. Click "Download PDF" button
3. PDF will be generated and downloaded

## 🔌 API Documentation

### Authentication

```bash
POST /api/auth/login/
{
  "username": "user",
  "password": "password"
}
```

### Crash Reports

```bash
# List all reports
GET /api/reports/

# Create report
POST /api/reports/
{
  "date": "2025-11-22",
  "location_city": "Hargeisa",
  ...
}

# Get specific report
GET /api/reports/{id}/

# Update report
PUT /api/reports/{id}/

# Delete report
DELETE /api/reports/{id}/

# Export reports
GET /api/reports/download-csv/?format=excel

# Download PDF
GET /api/reports/{id}/download_pdf/
```

### Chatbot

```bash
POST /api/chatbot/chat/chat/
{
  "message": "How do I create a report?",
  "session_id": "uuid-here"
}
```

### Analytics

```bash
GET /api/statistics/dashboard/?days=30
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 for Python code
- Use ESLint for JavaScript code
- Write tests for new features
- Update documentation as needed

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Abdifahtaho** - [GitHub](https://github.com/Abdifahtaho)

## 🙏 Acknowledgments

- Django REST Framework team
- React team
- Tailwind CSS team
- All contributors and supporters

## 📞 Support

For support, email ibnucabdule@gmail.com or open an issue on GitHub.

## 🗺️ Roadmap

- [ ] Mobile app (React Native)
- [ ] Real-time notifications
- [ ] Advanced analytics with ML
- [ ] Multi-language support
- [ ] Integration with mapping services
- [ ] Automated report generation from photos

## 📊 Project Status

**Status**: Active Development

**Version**: 1.0.0

**Last Updated**: November 2025

---

Made with ❤️ by Abdifahtaho