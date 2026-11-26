# CropSentry Backend

## Overview
CropSentry is an agricultural monitoring project that stores farmer information, farms, crops, crop observations, and uploaded crop images.

## Technologies Used
- Python
- Flask
- SQLite
- Pillow (image validation)
- REST API
- JSON

## Project Structure
```text
backend/
├── app.py
├── database.py
├── routes.py
├── cropsentry.db
└── uploads/
```

## How to Run
1. Activate the virtual environment.
2. Navigate to the backend directory.
3. Run the Flask application.

```bash
python app.py
```

Backend URL: `http://127.0.0.1:5000`

## API Endpoints

### Users
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/users` | Register a farmer |
| GET | `/api/users` | Get all users |
| GET | `/api/users/<user_id>` | Get a specific user |
| PUT | `/api/users/<user_id>` | Update user details |
| DELETE | `/api/users/<user_id>` | Delete a user |
| GET | `/api/users/<user_id>/farms` | Get farms belonging to a user |
| GET | `/api/users/<user_id>/crops` | Get crops belonging to a user |
| GET | `/api/users/<user_id>/observations` | Get observations belonging to a user |

### Farms
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/farms` | Create a farm |
| GET | `/api/farms` | Get all farms |
| GET | `/api/farms/<farm_id>` | Get a specific farm |
| PUT | `/api/farms/<farm_id>` | Update farm details |
| DELETE | `/api/farms/<farm_id>` | Delete a farm |
| GET | `/api/farms/<farm_id>/crops` | Get crops belonging to a farm |
| GET | `/api/farms/<farm_id>/observations` | Get observations for a farm |

### Crops
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/crops` | Add a crop |
| GET | `/api/crops` | Get all crops |
| GET | `/api/crops/<crop_id>` | Get a specific crop |
| PUT | `/api/crops/<crop_id>` | Update crop details |
| DELETE | `/api/crops/<crop_id>` | Delete a crop |
| GET | `/api/crops/<crop_id>/observations` | Get observations for a crop |

### Observations
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/observations` | Create a crop observation |
| GET | `/api/observations` | Get all observations |
| GET | `/api/observations/<observation_id>` | Get a specific observation |
| PUT | `/api/observations/<observation_id>` | Update an observation |
| DELETE | `/api/observations/<observation_id>` | Delete an observation |

### Image Handling
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/upload-image` | Upload a crop image |
| GET | `/api/uploads/<filename>` | View an uploaded image |

## Image Upload Validation
- Supported formats: JPG, JPEG and PNG
- Maximum file size: 5 MB
- Validates the actual image content
- Generates a unique filename for every uploaded image
- Stores uploaded images in the `uploads/` folder
- Returns the stored image path and information

## Database
The backend uses SQLite.

Database tables:
- `users`
- `farms`
- `crops`
- `observations`

Relationships:
- A user can have multiple farms.
- A farm can contain multiple crops.
- A crop can have multiple observations.
- Observations can contain image references.

## Error Handling
The API returns error responses for invalid IDs, missing data, missing image files, unsupported formats, and invalid image content.

Examples of tested errors:
- User not found
- Farm not found
- Crop not found
- Observation not found
- JSON data is required
- No image file provided
- Only JPG, JPEG and PNG images are allowed
- Uploaded file is not a valid image

## Testing
APIs were tested using `curl.exe` through the Windows Command Prompt.

Testing covered:
- Creating and retrieving records
- Updating and deleting records
- Fetching related records
- Image upload and viewing
- Invalid IDs
- Missing request data
- Invalid image formats
- Corrupted image files

## Developer
Backend and database/API development — CropSentry project.
