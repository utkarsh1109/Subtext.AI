const express = require('express');
const axios = require('axios');
const cors = require('cors');
const multer = require('multer');
const path = require('path');
const fs = require('fs');

const app = express();
app.use(express.json());
app.use(cors());

const PYTHON_BRAIN_URL = "http://127.0.0.1:8000";
const UPLOAD_DIR = path.join(__dirname, '../scripts-storage');

// Ensure storage folder exists
if (!fs.existsSync(UPLOAD_DIR)) fs.mkdirSync(UPLOAD_DIR);

// Multer Config: Save files with their original name
const storage = multer.diskStorage({
    destination: (req, file, cb) => cb(null, UPLOAD_DIR),
    filename: (req, file, cb) => cb(null, file.originalname)
});
const upload = multer({ storage: storage });

// NEW: Dynamic Upload Endpoint
// Inside your upload endpoint in server.js
const FormData = require('form-data'); // Ensure you have this installed

app.post('/api/upload-script', upload.single('script'), async (req, res) => {
    try {
        const form = new FormData();
        // Create a read stream from the saved file
        form.append('script', fs.createReadStream(req.file.path));

        const response = await axios.post(`${PYTHON_BRAIN_URL}/ingest`, form, {
            headers: { ...form.getHeaders() }
        });

        res.json({ message: "Success", fileName: req.file.filename });
    } catch (error) {
        console.error("Upload Error:", error.response?.data || error.message);
        res.status(500).json({ error: "Python Brain rejected the stream." });
    }
});

// Existing Analyst Endpoint
    app.post('/api/ask-coach', async (req, res) => {
        try {
            const response = await axios.post(`${PYTHON_BRAIN_URL}/coach`, {
                // Only forwarding the question to Python
                question: req.body.question
            });
            res.json(response.data);
        } catch (error) {
            res.status(500).json({ error: "Analysis failed." });
        }
    });

// Add this route to your existing Node server.js
app.post('/api/reset-session', async (req, res) => {
    try {
        await axios.post(`${PYTHON_BRAIN_URL}/reset`);
        console.log("--- [Architect] System Memory Reset ---");
        res.json({ message: "System ready for new script." });
    } catch (error) {
        res.status(500).json({ error: "Reset failed." });
    }
});

const PORT = 5000;
app.listen(PORT, () => {
    console.log(`🚀 [Architect] Dynamic Orchestrator running on http://localhost:${PORT}`);
});