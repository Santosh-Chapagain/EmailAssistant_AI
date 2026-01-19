# 📧 EmailBot - AI-Powered Email Assistant

An intelligent email generation bot powered by LLaMA 3 via Ollama, featuring memory capabilities, database persistence, file attachments, and both CLI and Web interfaces.

## ✨ Features

### Core Capabilities
✅ **AI-Powered Email Generation** - Uses LLaMA 3 local model via Ollama  
✅ **Memory System** - Remembers feedback and corrections across regenerations  
✅ **Database Integration** - SQLite database for history, drafts, templates, and learning  
✅ **File Attachments** - Send emails with PDF, DOC, images, Excel, ZIP files (up to 25MB)  
✅ **Web Interface** - Modern, responsive web UI with real-time preview  
✅ **CLI Interface** - Command-line interface for programmatic use  
✅ **Professional Formatting** - Context-aware tone and structure  
✅ **Gmail Integration** - Direct SMTP sending through Gmail  
✅ **Targeted Corrections** - Preserves original content when regenerating  
✅ **Clean Output** - No LLM preambles or formatting artifacts

### Advanced Features
📊 **Email History** - Track all sent emails with statistics  
📝 **Draft Auto-Save** - Automatically saves drafts during generation  
📋 **Template Library** - 6 default templates (Leave, Meeting, Complaint, Follow-up, Thank You, Introduction)  
🧠 **Feedback Learning** - Records and learns from common feedback patterns  
🔍 **Search & Pagination** - Search through history and manage large datasets  
📈 **Statistics Dashboard** - View usage stats and feedback insights

## 📁 Project Structure

```
EmailBot/
├── app.py                      # CLI application with agent flow
├── web_app.py                  # Flask web server with 15+ API endpoints
├── config/
│   ├── setting.py             # Configuration and environment variables
│   └── database.py            # SQLite database manager
├── tools/
│   ├── email_generator.py     # Email generation with memory & correction
│   ├── email_sender.py        # Gmail SMTP with attachment support
│   └── email_tool.py          # LangChain tool wrapper
├── prompts/
│   └── email_prompt.txt       # Email generation prompt template
├── templates/
│   └── index.html             # Web UI HTML
├── static/
│   ├── css/
│   │   └── style.css          # Modern gradient UI styling
│   └── js/
│       └── app.js             # Frontend JavaScript
├── uploads/                    # Temporary file storage for attachments
├── .env                        # Environment variables (not in repo)
├── emailbot.db                # SQLite database
├── requirement.txt            # Python dependencies
├── run_web_ui.bat             # Windows launcher
└── run_web_ui.ps1             # PowerShell launcher
```

## Prerequisites

1. **Python 3.10+** installed
2. **Ollama** installed with LLaMA 3 model
   ```bash
   # Install Ollama from https://ollama.ai
   ollama pull llama3
   ```
3. **Gmail App Password** - Enable 2FA and generate an app-specific password

## Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd C:\Users\Acer\OneDrive\Desktop\EmailBot
   ```

2. **Activate virtual environment**
   ```powershell
   .\venv310\Scripts\Activate.ps1
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Create/edit `.env` file:
   ```env
   EMAIL_ADDRESS=your-email@gmail.com
   EMAIL_APP_PASSWORD=your-app-password
   ```

## 🚀 Usage

### Option 1: Web Interface (Recommended)

```bash
python web_app.py
```

Then open your browser to: **http://localhost:5000**

**Features:**
- Modern, responsive UI with gradient design
- Real-time email preview
- File upload for attachments
- Feedback and regeneration
- Email history and statistics
- Draft management
- Template library

### Option 2: CLI Interface

```bash
python app.py
```

Edit `app.py` to customize:
```python
recipient = "recipient@example.com"
subject = "Your Subject"
context = "Your email context"

# Optional: Add file attachments
attachments = [
    r"C:\path\to\document.pdf",
    r"C:\path\to\image.jpg"
]
```

### Interactive Workflow

#### CLI Workflow:
1. **Email Generation**: Bot generates an email based on your context
2. **Review**: Review the generated email
3. **Decision**:
   - Type `yes` → Send the email immediately
   - Type `no` → Provide feedback or exit
4. **Feedback Loop** (if you said no):
   - Provide specific feedback (e.g., "too casual", "add technical details")
   - Bot regenerates with your corrections applied
   - Memory preserves original email and only fixes specific issues
   - Repeat until satisfied

#### Web Workflow:
1. **Compose**: Fill in recipient, subject, and context
2. **Upload** (Optional): Attach files (PDF, DOC, images, etc.)
3. **Generate**: Click "Generate Email" to create draft
4. **Review**: Preview the generated email
5. **Feedback** (Optional): Click "Provide Feedback & Regenerate" to improve
6. **Send**: Click "Send Email" and enter recipient email address
7. **History**: View sent emails in the history tab

### Example Session

```
============================================================
Generated Email (Attempt #1):
============================================================
Subject: Request for Collaboration

Dear Devsign CEO,
[...email content...]
============================================================

Do you want to send this email? (yes/no): no

What do you want to do?
  [1] Provide feedback and regenerate email
  [2] Exit
Choice (1/2): 1

Please provide your feedback: Too formal, make it more friendly and mention web development expertise

Feedback saved. Regenerating email...

============================================================
Generated Email (Attempt #2):
============================================================
[...improved email with your feedback applied...]
```

## 📎 File Attachments

### Supported File Types
- **Documents**: PDF, DOC, DOCX, TXT
- **Images**: JPG, JPEG, PNG, GIF
- **Spreadsheets**: CSV, XLSX, XLS
- **Archives**: ZIP

### Size Limit
- **Maximum**: 25MB per file
- Multiple files can be attached to a single email

### Web Interface
1. Click "Choose Files" in the Attachments section
2. Select one or more files
3. Files will upload automatically and display below
4. Generate and send as normal

### CLI Interface
```python
attachments = [
    r"C:\Documents\Resume.pdf",
    r"C:\Images\Photo.jpg",
    r"C:\Data\Report.xlsx"
]
email_agent_flow(recipient, subject, context, attachments)
```

## 🗄️ Database Features

### Email History
- Stores all sent emails with metadata
- Tracks generation count and feedback used
- Search and pagination support
- Export capabilities

### Drafts
- Auto-saves drafts during generation
- Tracks generation attempts
- Preserves feedback history
- Load and continue editing

### Templates
- 6 default templates included:
  - Sick Leave Request
  - Meeting Request
  - Complaint/Issue Report
  - Follow-up Email
  - Thank You Email
  - Introduction Email
- Track template usage
- Add custom templates

### Feedback Learning
- Records all feedback patterns
- Identifies common corrections
- Helps improve future generations
- View most common feedback

## 🎨 Customization

### Modify Email Parameters

Edit [app.py](app.py#L67-L69):

```python
recipient = "recipient@example.com"
subject = "Your Subject"
context = "Your email context"
```

### Customize Email Prompt

Edit [prompts/email_prompt.txt](prompts/email_prompt.txt) to change tone, structure, or rules.

### Change LLM Model

Edit [tools/email_generator.py](tools/email_generator.py#L7):

```python
llm = ChatOllama(model="llama3")  # Change to your preferred model
```

## 🧠 Memory System

The bot includes an `EmailMemory` class that:
- **Tracks all feedback** you provide across regenerations
- **Stores previous email** to enable targeted corrections
- **Accumulates corrections** without losing context
- **Two-mode generation**:
  - **Creative mode** for first generation
  - **Correction mode** for regenerations (preserves original, fixes issues only)
- **Clears automatically** after successful email send

**How it works:**
- First generation: Creates email from scratch with creative freedom
- Regeneration: Receives original email + specific feedback
- Each piece of feedback is numbered and accumulated
- The LLM sees: "PREVIOUS FEEDBACK: 1. [feedback1] 2. [feedback2]..."
- Correction prompt ensures only requested changes are made
- Original content and structure are preserved

**Clean Output:**
- Regex-based preamble removal
- No "Here is the email:" or similar phrases
- Output starts directly with "Subject:"
- Professional, clean formatting

## 🌐 Web API Endpoints

The Flask web app provides 15+ RESTful API endpoints:

### Email Operations
- `POST /generate` - Generate new email
- `POST /regenerate` - Regenerate with feedback
- `POST /send` - Send email with attachments
- `POST /upload` - Upload file attachments
- `POST /clear` - Clear memory and session
- `GET /status` - Get memory status

### Database Operations
- `GET /history` - Get email history (with pagination)
- `GET /history/<id>` - Get specific email
- `GET /drafts` - Get all drafts
- `GET /drafts/<id>` - Get specific draft
- `PUT /drafts/<id>` - Update draft
- `DELETE /drafts/<id>` - Delete draft
- `GET /templates` - Get all templates
- `GET /stats` - Get usage statistics
- `GET /feedback/common` - Get common feedback patterns

## 🛠️ Technical Stack

### Backend
- **LangChain** - LLM orchestration framework
- **Ollama** - Local LLM inference (LLaMA 3)
- **Flask** - Web framework
- **SQLite** - Database for persistence
- **Python-dotenv** - Environment variable management
- **smtplib** - Email sending via Gmail SMTP
- **Pydantic** - Data validation for tools
- **Werkzeug** - Secure file handling

### Frontend
- **HTML5** - Semantic markup
- **CSS3** - Modern gradient design with animations
- **JavaScript (ES6+)** - Fetch API for AJAX calls
- **Responsive Design** - Mobile-friendly interface

## 🔧 Troubleshooting

### Ollama Connection Issues
```bash
# Make sure Ollama is running
ollama serve

# Verify llama3 is installed
ollama list

# Pull llama3 if needed
ollama pull llama3
```

### Gmail Authentication Errors
- Enable 2-Factor Authentication on Gmail
- Generate App Password: Google Account → Security → App Passwords
- Use the 16-character app password in `.env`
- Ensure SMTP is enabled in Gmail settings

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirement.txt --force-reinstall
```

### Web App Not Starting
```bash
# Check if port 5000 is available
netstat -ano | findstr :5000

# Try different port
$env:FLASK_RUN_PORT=5001; python web_app.py
```

### File Upload Issues
- Check file size (must be under 25MB)
- Verify file type is in allowed list
- Ensure `uploads/` folder exists
- Check disk space

### Database Errors
```bash
# Reinitialize database
python -c "from config.database import EmailDatabase, initialize_default_templates; db = EmailDatabase(); initialize_default_templates()"
```

## 🔒 Security Notes

⚠️ **Never commit `.env` file to version control**  
⚠️ **Keep your Gmail app password secure**  
⚠️ **Use app-specific passwords, not your main Gmail password**  
⚠️ **File uploads are validated and sanitized**  
⚠️ **Temporary files are auto-deleted after sending**  
⚠️ **Database contains sensitive email content - protect accordingly**

## 📊 Statistics & Analytics

View comprehensive statistics in the web interface:
- Total emails sent
- Total drafts saved
- Template usage counts
- Common feedback patterns
- Generation success rates
- Average corrections per email

## 🎯 Use Cases

### Professional Communication
- Job applications with resume attachments
- Meeting requests with agenda files
- Project updates with reports and charts
- Client communications with invoices

### Academic
- Assignment submissions with documents
- Research collaboration emails
- Faculty communications
- Course-related correspondence

### Business
- Leave requests with medical certificates
- Complaint reports with evidence
- Follow-up emails with meeting notes
- Introduction emails with portfolios

## 🚀 Quick Start Commands

```bash
# Web Interface
python web_app.py

# Or use launcher scripts
.\run_web_ui.bat        # Windows
.\run_web_ui.ps1        # PowerShell

# CLI Interface
python app.py

# Test database
python -c "from config.database import EmailDatabase; db = EmailDatabase(); print(db.get_statistics())"
```

## 🎨 Screenshots

### Web Interface
- **Modern gradient purple theme**
- **Responsive design for all devices**
- **Real-time email preview**
- **File attachment display**
- **Feedback history tracking**
- **Toast notifications for user feedback**

## 🔄 Development Roadmap

### Completed ✅
- [x] AI-powered email generation with LLaMA 3
- [x] Memory system with feedback tracking
- [x] Database integration (SQLite)
- [x] Email history and drafts
- [x] Template library
- [x] File attachment support (up to 25MB)
- [x] Web UI with modern design
- [x] Targeted correction (preserves original content)
- [x] Clean output (no LLM preambles)
- [x] Statistics dashboard
- [x] Search and pagination
- [x] Feedback learning system

### Future Enhancements 🚀
- [ ] Dark mode toggle
- [ ] Email scheduling
- [ ] Multiple recipient support
- [ ] CC/BCC functionality
- [ ] Rich text editor
- [ ] Image compression for attachments
- [ ] Email templates with variables
- [ ] OAuth2 authentication
- [ ] Multi-language support
- [ ] Export history to CSV/PDF
- [ ] Email signature management
- [ ] Undo/Redo functionality

## 📝 Changelog

### Version 2.0 (Current)
- Added file attachment support (PDF, DOC, images, Excel, ZIP)
- Implemented SQLite database for persistence
- Created web interface with Flask
- Added email history tracking
- Implemented draft auto-save
- Added template library (6 default templates)
- Implemented feedback learning system
- Added targeted correction mode
- Removed LLM output preambles
- Added statistics dashboard
- Implemented search and pagination

### Version 1.0
- Initial CLI implementation
- LLaMA 3 integration via Ollama
- Basic memory system
- Gmail SMTP integration
- LangChain tool wrapper

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

## 📄 License

MIT License - Feel free to use and modify

## 👤 Author

**Santosh Chapagain**

---

## 💡 Tips & Best Practices

### Email Generation
- Be specific in your context/details
- Mention desired tone (formal/casual)
- Include all relevant information upfront
- Use templates for common email types

### Feedback
- Be specific: "Add technical details" not "improve it"
- Focus on one aspect at a time
- Use targeted corrections to preserve good content
- Build upon previous feedback

### File Attachments
- Keep files under 25MB
- Use common formats for better compatibility
- Compress large files before attaching
- Check recipient's email size limits
- Scan files for viruses before attaching

### Database Management
- Regularly check email history for insights
- Delete old drafts to save space
- Use templates for frequently sent emails
- Review common feedback to improve prompts

---

**🎉 Enjoy your AI-powered email assistant with full attachment support!**
