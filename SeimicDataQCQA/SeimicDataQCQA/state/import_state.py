"""
Import state management for file upload and data import operations.
"""

import reflex as rx
from datetime import datetime, date
from typing import Optional, List, Dict
from pathlib import Path
import tempfile


class ImportState(rx.State):
    """State for managing file import operations"""
    
    # Import progress
    is_importing: bool = False
    import_progress: int = 0
    import_status: str = "Ready to import"
    
    # File selection
    selected_file_type: str = "VP"
    production_date_str: str = datetime.now().strftime("%Y-%m-%d")
    project_name: str = "25BB"
    
    # Import results
    import_success: bool = False
    imported_file_name: str = ""
    records_imported: int = 0
    import_error: str = ""
    
    # Import history
    import_log: List[Dict] = []
    
    # Batch import
    batch_files: List[str] = []
    batch_total: int = 0
    batch_completed: int = 0
    current_batch_file: str = ""
    
    def set_file_type(self, file_type: str):
        """Set the selected file type"""
        self.selected_file_type = file_type
    
    def set_production_date(self, date_str: str):
        """Set production date for import"""
        self.production_date_str = date_str
    
    def set_project_name(self, name: str):
        """Set project name"""
        self.project_name = name
    
    async def handle_upload(self, files: List[rx.UploadFile]):
        """
        Handle file upload from rx.upload component.
        
        Args:
            files: List of uploaded files from Reflex upload
        """
        if not files:
            self.import_error = "No file selected"
            self.import_log.append({
                'timestamp': datetime.now().strftime("%H:%M:%S"),
                'message': "❌ No file selected",
            })
            return
        
        # Reset state
        self.is_importing = True
        self.import_progress = 0
        self.import_success = False
        self.import_error = ""
        
        # Get first file
        upload_file = files[0]
        self.imported_file_name = upload_file.filename
        
        self.import_status = "Uploading file..."
        self.import_log.append({
            'timestamp': datetime.now().strftime("%H:%M:%S"),
            'message': f"📤 Uploading {self.imported_file_name} ({self.selected_file_type} format)",
        })
        
        # Save to temporary location
        try:
            # Create temp directory if it doesn't exist
            import os
            temp_dir = Path("temp_uploads")
            temp_dir.mkdir(exist_ok=True)
            
            # Save uploaded file
            temp_path = temp_dir / upload_file.filename
            file_data = await upload_file.read()
            with open(temp_path, "wb") as f:
                f.write(file_data)
            
            self.import_progress = 20
            self.import_status = "File uploaded, starting import..."
            
            # Import the file
            result = self._import_file(str(temp_path))
            
            if result['success']:
                self.import_success = True
                self.records_imported = result.get('records_imported', 0)
                self.import_status = f"✅ Successfully imported {self.records_imported} records"
                self.import_progress = 100
                
                self.import_log.append({
                    'timestamp': datetime.now().strftime("%H:%M:%S"),
                    'message': f"✅ {self.imported_file_name}: {self.records_imported} records imported",
                })
            else:
                self.import_success = False
                self.import_error = result.get('error', 'Unknown error')
                self.import_status = f"❌ Import failed: {self.import_error}"
                
                self.import_log.append({
                    'timestamp': datetime.now().strftime("%H:%M:%S"),
                    'message': f"❌ {self.imported_file_name}: {self.import_error}",
                })
            
            # Cleanup temp file
            temp_path.unlink(missing_ok=True)
            
        except Exception as e:
            self.import_success = False
            self.import_error = str(e)
            self.import_status = f"❌ Error: {str(e)}"
            
            self.import_log.append({
                'timestamp': datetime.now().strftime("%H:%M:%S"),
                'message': f"❌ Error: {str(e)}",
            })
        
        finally:
            self.is_importing = False
    
    def _import_file(self, file_path: str) -> Dict:
        """
        Import file into database.
        
        Args:
            file_path: Path to file to import
            
        Returns:
            Result dictionary
        """
        try:
            from ..database.session import get_session
            from ..database.import_service import ImportService
            
            # Get session
            db_path = "data/seismic_qc.db"
            session = get_session(db_path)
            
            # Create import service
            import_service = ImportService(session, "config/seis_config.json")
            
            # Parse production date
            prod_date = datetime.strptime(self.production_date_str, "%Y-%m-%d").date()
            
            # Import based on type
            if self.selected_file_type == "VP":
                self.import_status = "Importing VP data..."
                self.import_progress = 50
                result = import_service.import_vp_file(
                    file_path,
                    prod_date,
                    self.project_name
                )
            elif self.selected_file_type == "VAPS":
                self.import_status = "Importing VAPS data..."
                self.import_progress = 50
                result = import_service.import_vaps_file(
                    file_path,
                    prod_date,
                    self.project_name
                )
            elif self.selected_file_type == "Node Quantum":
                self.import_status = "Importing Node data..."
                self.import_progress = 50
                result = import_service.import_node_file(
                    file_path,
                    prod_date,
                    self.project_name
                )
            elif self.selected_file_type == "SPS":
                self.import_status = "Importing SPS data..."
                self.import_progress = 50
                result = import_service.import_sps_file(
                    file_path,
                    self.project_name
                )
            else:
                return {
                    'success': False,
                    'error': f"Unknown file type: {self.selected_file_type}"
                }
            
            session.close()
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def reset_import(self):
        """Reset import state"""
        self.is_importing = False
        self.import_progress = 0
        self.import_status = "Ready to import"
        self.import_success = False
        self.imported_file_name = ""
        self.records_imported = 0
        self.import_error = ""
    
    def clear_log(self):
        """Clear import log"""
        self.import_log = []
