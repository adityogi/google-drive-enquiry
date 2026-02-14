"""
Google Drive File Inventory (Drive Only Version)
This script retrieves file names, paths, and hashes from Google Drive only.

Prerequisites:
1. Install required packages: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
2. Set up a Google Cloud Project and enable Drive API
3. Download OAuth 2.0 credentials (credentials.json) from Google Cloud Console
"""

import os
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scope required for accessing Drive
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

class GoogleDriveInventory:
    def __init__(self, credentials_file='credentials.json'):
        """Initialize the inventory manager with credentials."""
        self.credentials_file = credentials_file
        self.creds = None
        self.drive_service = None
        self.authenticate()
    
    def authenticate(self):
        """Authenticate with Google Drive API."""
        # Check if token.pickle exists (stores user's access and refresh tokens)
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                self.creds = pickle.load(token)
        
        # If credentials are invalid or don't exist, let user log in
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                self.creds = flow.run_local_server(port=0)
            
            # Save credentials for future use
            with open('token.pickle', 'wb') as token:
                pickle.dump(self.creds, token)
        
        # Build the service
        self.drive_service = build('drive', 'v3', credentials=self.creds)
        print("Authentication successful!")
    
    def get_drive_files(self, folder_id='root', path=''):
        """
        Recursively get all files from Google Drive with their paths and hashes.
        
        Args:
            folder_id: ID of the folder to start from (default: 'root' for My Drive)
            path: Current path string for tracking file location
        
        Returns:
            List of dictionaries containing file information
        """
        files_list = []
        page_token = None
        
        while True:
            try:
                # Query for files in the current folder
                results = self.drive_service.files().list(
                    q=f"'{folder_id}' in parents and trashed=false",
                    pageSize=100,
                    fields="nextPageToken, files(id, name, mimeType, md5Checksum, size, modifiedTime, parents, webViewLink)",
                    pageToken=page_token
                ).execute()
                
                items = results.get('files', [])
                
                for item in items:
                    file_path = os.path.join(path, item['name'])
                    
                    # If it's a folder, recurse into it
                    if item['mimeType'] == 'application/vnd.google-apps.folder':
                        print(f"Scanning folder: {file_path}")
                        files_list.extend(self.get_drive_files(item['id'], file_path))
                    else:
                        file_info = {
                            'name': item['name'],
                            'path': file_path,
                            'id': item['id'],
                            'mime_type': item['mimeType'],
                            'md5_hash': item.get('md5Checksum', 'N/A (Google Workspace file)'),
                            'size': item.get('size', 'N/A'),
                            'modified_time': item.get('modifiedTime', 'N/A'),
                            'web_link': item.get('webViewLink', 'N/A')
                        }
                        files_list.append(file_info)
                        print(f"Found: {file_path}")
                
                page_token = results.get('nextPageToken')
                if not page_token:
                    break
                    
            except Exception as e:
                print(f"Error processing folder {path}: {str(e)}")
                break
        
        return files_list
    
    def save_to_csv(self, files_list, output_file='google_drive_inventory.csv'):
        """Save the files list to a CSV file."""
        import csv
        
        if not files_list:
            print("No files to save.")
            return
        
        # Get all unique keys from all dictionaries
        fieldnames = set()
        for file_info in files_list:
            fieldnames.update(file_info.keys())
        fieldnames = sorted(list(fieldnames))
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(files_list)
        
        print(f"\nInventory saved to {output_file}")
        print(f"Total files: {len(files_list)}")


def main():
    """Main function to run the inventory."""
    print("=" * 60)
    print("Google Drive File Inventory")
    print("=" * 60)
    print()
    
    # Initialize the inventory manager
    inventory = GoogleDriveInventory(credentials_file="client_secret_381673453416-ota6rtfuljpqjdiba94ogg44jvk5nb84.apps.googleusercontent.com.json") 
    
    # Get files from Google Drive
    print("\n--- Scanning Google Drive ---")
    drive_files = inventory.get_drive_files()
    print(f"Found {len(drive_files)} files in Google Drive")
    
    # Save to CSV
    print("\n--- Saving Results ---")
    inventory.save_to_csv(drive_files)
    
    # Print summary
    print("\n" + "=" * 60)
    print(f"Total files inventoried: {len(drive_files)}")
    print("=" * 60)


if __name__ == '__main__':
    main()
