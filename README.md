# AutoCurator-NotebookLM

AutoCurator-NotebookLM is a Python application that automatically collects educational YouTube videos from a playlist, summarizes them using OpenAI GPT, uploads weekly digests to Google Drive, and syncs with NotebookLM for exploration and audio overview.

## 🚀 Features

- **YouTube Collector**: Fetches videos and transcripts from a specified YouTube playlist
- **AI Summarizer**: Uses OpenAI GPT to generate concise summaries of video content
- **Weekly Digest Builder**: Combines summaries into a well-formatted weekly digest
- **Google Drive Integration**: Uploads digests to Google Drive for NotebookLM ingestion
- **Email Notifications**: Sends weekly email reports with digest links
- **NotebookLM Integration**: Automatically adds digests to your NotebookLM sources

## 📋 Requirements

- Python 3.10+
- Windows OS
- Google account with Drive and Gmail API access
- OpenAI API key
- YouTube playlist with educational content
- NotebookLM access (with Google Drive source connected)

## 🔧 Installation

1. **Clone the repository**

```bash
git clone https://github.com/sohamds1/AutoCurator-NotebookLM.git
cd AutoCurator-NotebookLM
```

2. **Create and activate a virtual environment**

```bash
python -m venv venv
venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set up environment variables**

Copy the example environment file and edit it with your credentials:

```bash
copy .env.example .env
```

Edit the `.env` file with your:
- OpenAI API key
- Google Drive folder ID
- YouTube playlist ID
- Email notification settings

## 🔑 Google API Setup

1. **Create a Google Cloud Project**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project
   - Enable the Google Drive API and Gmail API

2. **Create OAuth 2.0 credentials**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Application type: Desktop application
   - Download the credentials JSON file
   - Rename it to `client_secret.json` and place it in the project root

3. **First Run Authentication**
   - The first time you run the application, it will open a browser window
   - Log in with your Google account and grant the requested permissions
   - This will create a `token.pickle` file for future authentication

## 🏃‍♂️ Usage

### Manual Run

To run the application manually:

```bash
python main.py
```

### Scheduled Task (Windows)

To set up a weekly scheduled task:

1. Open Task Scheduler
2. Click "Create Basic Task"
3. Name it "AutoCurator Weekly Run"
4. Select "Weekly" trigger
5. Choose your preferred day and time
6. Select "Start a program"
7. Program/script: `<path-to-python>\python.exe`
8. Add arguments: `<path-to-project>\main.py`
9. Start in: `<path-to-project>`
10. Finish the wizard

## 📧 Email Notification Setup

### Gmail API (Local Runs)

1. Make sure you've enabled the Gmail API in your Google Cloud project
2. Set `ENABLE_EMAIL=true` in your `.env` file
3. Configure `EMAIL_FROM` and `EMAIL_TO` in your `.env` file

### SendGrid API (CI/CD)

1. Create a [SendGrid](https://sendgrid.com/) account
2. Create an API key with "Mail Send" permissions
3. Set `ENABLE_EMAIL=true` in your `.env` file
4. Configure `SENDGRID_API_KEY`, `SENDGRID_FROM`, and `SENDGRID_TO` in your `.env` file

## 🔄 GitHub Actions (Optional)

The repository includes a GitHub Actions workflow file that can run the application on a schedule:

1. Fork this repository to your GitHub account
2. Go to your repository's "Settings" > "Secrets and variables" > "Actions"
3. Add the following repository secrets:
   - `OPENAI_API_KEY`
   - `GOOGLE_DRIVE_FOLDER_ID`
   - `YT_PLAYLIST_ID`
   - `CLIENT_SECRET_JSON` (base64-encoded content of your client_secret.json)
   - `TOKEN_PICKLE` (base64-encoded content of your token.pickle after local authentication)
   - `SENDGRID_API_KEY` (if using SendGrid)
   - `SENDGRID_FROM` (if using SendGrid)
   - `SENDGRID_TO` (if using SendGrid)

## 🔗 NotebookLM Integration

To connect your Google Drive folder to NotebookLM:

1. Go to [NotebookLM](https://notebooklm.google.com/)
2. Click "Create a new notebook"
3. Click "Add source" > "Google Drive"
4. Select the folder where AutoCurator uploads digests
5. NotebookLM will automatically ingest new documents as they're added

## 🔒 Security Notes

- Store your `.env` file securely and never commit it to version control
- Keep your `client_secret.json` and `token.pickle` files secure
- Consider using a dedicated Google account for API access
- Review API permissions regularly
- For GitHub Actions, use repository secrets for sensitive information

## ❓ FAQ

**Q: How often should I run AutoCurator?**
A: Weekly is recommended, but you can adjust based on your YouTube playlist update frequency.

**Q: What if a video doesn't have a transcript?**
A: The application will log a warning and skip that video gracefully.

**Q: Can I customize the summary format?**
A: Yes, you can modify the prompt in `summarizer.py` to change the summary format.

**Q: How do I add more YouTube playlists?**
A: You can create multiple `.env` files and run the application with different configurations.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)

5. Open a Pull Request
