const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { v4: uuidv4 } = require('uuid');

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

// Configure multer for file uploads
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    const uploadDir = 'uploads/';
    if (!fs.existsSync(uploadDir)) {
      fs.mkdirSync(uploadDir, { recursive: true });
    }
    cb(null, uploadDir);
  },
  filename: function (req, file, cb) {
    cb(null, Date.now() + '-' + file.originalname);
  }
});

const upload = multer({ storage: storage });

// In-memory storage for crash reports (in production, use a database)
let crashReports = [];

// Routes
app.get('/api/reports', (req, res) => {
  res.json(crashReports);
});

app.get('/api/reports/:id', (req, res) => {
  const report = crashReports.find(r => r.id === req.params.id);
  if (report) {
    res.json(report);
  } else {
    res.status(404).json({ error: 'Report not found' });
  }
});

app.post('/api/reports', upload.single('diagram'), (req, res) => {
  try {
    const reportData = {
      id: uuidv4(),
      timestamp: new Date().toISOString(),
      ...req.body,
      diagram: req.file ? req.file.filename : null
    };

    // Parse JSON fields
    if (reportData.vehiclesInvolved) {
      reportData.vehiclesInvolved = JSON.parse(reportData.vehiclesInvolved);
    }
    if (reportData.injuredPersons) {
      reportData.injuredPersons = JSON.parse(reportData.injuredPersons);
    }
    if (reportData.environmentalConditions) {
      reportData.environmentalConditions = JSON.parse(reportData.environmentalConditions);
    }
    if (reportData.collisionType) {
      reportData.collisionType = JSON.parse(reportData.collisionType);
    }
    if (reportData.roadwayConditions) {
      reportData.roadwayConditions = JSON.parse(reportData.roadwayConditions);
    }

    crashReports.push(reportData);
    
    res.status(201).json({
      message: 'Crash report submitted successfully',
      reportId: reportData.id,
      report: reportData
    });
  } catch (error) {
    console.error('Error submitting report:', error);
    res.status(500).json({ error: 'Failed to submit crash report' });
  }
});

app.put('/api/reports/:id', (req, res) => {
  const index = crashReports.findIndex(r => r.id === req.params.id);
  if (index !== -1) {
    crashReports[index] = { ...crashReports[index], ...req.body };
    res.json(crashReports[index]);
  } else {
    res.status(404).json({ error: 'Report not found' });
  }
});

app.delete('/api/reports/:id', (req, res) => {
  const index = crashReports.findIndex(r => r.id === req.params.id);
  if (index !== -1) {
    crashReports.splice(index, 1);
    res.json({ message: 'Report deleted successfully' });
  } else {
    res.status(404).json({ error: 'Report not found' });
  }
});

// Serve uploaded files
app.use('/uploads', express.static('uploads'));

// Health check
app.get('/api/health', (req, res) => {
  res.json({ status: 'OK', timestamp: new Date().toISOString() });
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
  console.log(`Health check: http://localhost:${PORT}/api/health`);
}); 