# Google Drive and Photos File Inventory - Setup Guide

## Overview
This program retrieves file names, paths, and MD5 hashes from both Google Drive and Google Photos and exports them to a CSV file.

## Prerequisites
- Python 3.7 or higher
- A Google account with Drive and Photos access
- Internet connection

## Setup Instructions

### 1. Install Required Packages
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

### 2. Set Up Google Cloud Project

#### a. Create a Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Name your project (e.g., "Drive Photos Inventory")
4. Click "Create"

#### b. Enable Required APIs
1. In the Cloud Console, go to "APIs & Services" → "Library"
2. Search for and enable:
   - **Google Drive API**
   - **Google Photos Library API**

#### c. Create OAuth 2.0 Credentials
1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure the OAuth consent screen:
   - Choose "External" user type
   - Fill in app name, user support email, and developer contact
   - Add scopes: `https://www.googleapis.com/auth/drive.readonly` and `https://www.googleapis.com/auth/photoslibrary.readonly`
   - Add your email as a test user
   - Click "Save and Continue"
4. Back to credentials, select application type: "Desktop app"
5. Name it (e.g., "Desktop Client")
6. Click "Create"
7. Download the JSON file
8. Rename it to `credentials.json` and place it in the same directory as the script

### 3. Run the Program

```bash
python google_files_inventory.py
```

### 4. First Run Authentication
- A browser window will open
- Sign in with your Google account
- Grant permissions to access Drive and Photos
- The authentication token will be saved in `token.pickle` for future runs

## Output

The program creates a CSV file named `google_files_inventory.csv` with the following columns:

### For Google Drive files:
- **source**: "Google Drive"
- **name**: File name
- **path**: Full path from root
- **id**: Google Drive file ID
- **mime_type**: File MIME type
- **md5_hash**: MD5 checksum (for regular files)
- **size**: File size in bytes
- **modified_time**: Last modified timestamp

### For Google Photos:
- **source**: "Google Photos"
- **name**: Photo/video filename
- **path**: Same as filename (Photos doesn't use folder structure)
- **id**: Google Photos media item ID
- **mime_type**: File MIME type
- **md5_hash**: "N/A" (not provided by Photos API)
- **creation_time**: When the photo/video was taken
- **base_url**: Temporary URL to access the media

## Important Notes

### Google Workspace Files
- Google Docs, Sheets, and Slides don't have MD5 hashes
- These will show "N/A (Google Workspace file)" in the hash column
- They must be exported to get a hash

### Google Photos Limitations
- The Google Photos API doesn't provide MD5 hashes
- Photos are not organized in traditional folder structures
- The API provides creation time instead of modified time

### Rate Limits
- The script processes files in batches of 100
- Large libraries may take time to scan
- If you hit rate limits, wait a few minutes and run again

## Troubleshooting

### "credentials.json not found"
- Make sure you downloaded the OAuth credentials
- Rename the file to exactly `credentials.json`
- Place it in the same folder as the script

### "Access blocked" during authentication
- Go back to OAuth consent screen in Cloud Console
- Add your email to "Test users"
- Make sure both APIs are enabled

### "Invalid grant" error
- Delete `token.pickle`
- Run the script again to re-authenticate

### Script runs slowly
- This is normal for large libraries (thousands of files)
- The script prints progress as it scans
- You can interrupt with Ctrl+C and resume later

## Security Notes

- Keep `credentials.json` and `token.pickle` secure
- Don't share these files or commit them to version control
- Add them to `.gitignore` if using Git
- The OAuth tokens expire; the script will automatically refresh them

## Customization

You can modify the script to:
- Scan specific folders by changing the `folder_id` parameter
- Filter by file type or date
- Export to different formats (JSON, Excel, etc.)
- Add additional metadata fields

## Support

For issues with:
- Google APIs: Check [Google API documentation](https://developers.google.com/drive/api)
- OAuth setup: See [OAuth 2.0 guide](https://developers.google.com/identity/protocols/oauth2)
