# React Flow Workflow Builder with Python Execution Backend

A visual workflow builder using React Flow with a Python execution backend. Build complex workflows visually and execute them with JSON schema-based definitions.

## Features

- **Visual Workflow Builder**: Drag-and-drop interface using React Flow
- **JSON Schema Based**: All workflows are defined using JSON schemas for easy serialization and version control
- **Python Execution Backend**: FastAPI-based backend for executing workflows with custom Python scripts
- **Four Node Types**:
  - **Input Nodes**: Receive data (text, number, JSON, file)
  - **Process Nodes**: Transform data with built-in operations or custom Python scripts
  - **Condition Nodes**: Evaluate conditions and branch logic
  - **Output Nodes**: Output results to console, file, API, or database
- **Import/Export**: Save and load workflows as JSON files
- **Real-time Execution**: Execute workflows and see results instantly
- **Validation**: Workflow validation with error reporting

## Architecture

```
├── frontend/              # React + React Flow application
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── schemas/      # JSON schema definitions
│   │   └── utils/        # Utility functions
│   └── package.json
│
├── backend/              # Python FastAPI application
│   ├── app/             # FastAPI application
│   │   └── main.py      # API endpoints
│   ├── schemas/         # Pydantic models
│   │   └── workflow_schema.py
│   ├── executors/       # Workflow execution engine
│   │   └── workflow_executor.py
│   └── requirements.txt
│
└── examples/            # Example workflow files
    ├── simple_workflow.json
    └── data_processing_workflow.json
```

## Installation

### Prerequisites

- Node.js 18+ and npm
- Python 3.9+

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

## Running the Application

### Start Backend

```bash
# From project root
chmod +x start_backend.sh
./start_backend.sh

# Or manually:
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at http://localhost:8000

### Start Frontend

```bash
# From project root
chmod +x start_frontend.sh
./start_frontend.sh

# Or manually:
cd frontend
npm run dev
```

The frontend will be available at http://localhost:3000

## Usage

### Creating a Workflow

1. Open http://localhost:3000 in your browser
2. Click the node type buttons to add nodes:
   - **+ Input**: Add an input node
   - **+ Process**: Add a process node
   - **+ Condition**: Add a condition node
   - **+ Output**: Add an output node
3. Click and drag from a node's bottom handle to another node's top handle to create connections
4. Click a node to configure it in the right panel

### Configuring Nodes

#### Input Node
- **Input Type**: text, number, json, or file
- **Default Value**: Initial value for the input

#### Process Node
- **Operation**:
  - `transform`: Simple data transformation
  - `filter`: Filter lists based on criteria
  - `aggregate`: Aggregate operations (sum, avg, count)
  - `custom`: Run custom Python code
- **Python Script**: Custom Python code (available as `input_data`, return `output`)
- **Parameters**: JSON object with additional parameters

Example custom script:
```python
# Double the input value
output = input_data * 2
```

#### Condition Node
- **Condition Field**: Field to evaluate (leave empty for whole value)
- **Operator**: ==, !=, >, <, >=, <=, contains
- **Value**: Value to compare against

#### Output Node
- **Output Type**: console, file, api, or database
- **Destination**: Output destination (path, URL, etc.)

### Executing Workflows

1. Build your workflow by adding and connecting nodes
2. Configure each node as needed
3. Click **Execute** to run the workflow
4. View execution results in the right panel

### Importing/Exporting

- **Export**: Click the **Export** button to save the workflow as JSON
- **Import**: Click the **Import** button and select a JSON workflow file

## API Endpoints

### POST /api/execute
Execute a workflow with inputs.

**Request Body:**
```json
{
  "workflow": {
    "id": "workflow_1",
    "name": "My Workflow",
    "nodes": [...],
    "edges": [...]
  },
  "inputs": {
    "key": "value"
  }
}
```

**Response:**
```json
{
  "success": true,
  "outputs": {...},
  "errors": [],
  "execution_log": [...]
}
```

### POST /api/validate
Validate a workflow structure.

**Request Body:**
```json
{
  "id": "workflow_1",
  "name": "My Workflow",
  "nodes": [...],
  "edges": [...]
}
```

### GET /api/node-types
Get available node types and their configuration schemas.

## JSON Schema Structure

### Workflow Schema

```json
{
  "id": "unique_id",
  "name": "Workflow Name",
  "nodes": [
    {
      "id": "node_1",
      "type": "input|process|condition|output",
      "position": {"x": 0, "y": 0},
      "data": {
        "label": "Node Label",
        "config": {...}
      }
    }
  ],
  "edges": [
    {
      "id": "edge_1",
      "source": "node_1",
      "target": "node_2"
    }
  ]
}
```

## Examples

See the `examples/` directory for sample workflows:

- **simple_workflow.json**: Basic math operations with conditions
- **data_processing_workflow.json**: Data aggregation with multiple outputs

### Testing Workflows Directly

You can test workflows without the frontend:

```bash
cd backend
python test_workflow.py
```

## Development

### Frontend Development

```bash
cd frontend
npm run dev        # Start dev server
npm run build      # Build for production
npm run preview    # Preview production build
```

### Backend Development

```bash
cd backend
python -m uvicorn app.main:app --reload  # Start with hot reload
python test_workflow.py                   # Run workflow tests
```

## Technology Stack

### Frontend
- React 18
- React Flow 11
- Vite
- Axios

### Backend
- FastAPI
- Pydantic
- Uvicorn
- Python 3.9+

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - feel free to use this project for any purpose.

## Future Enhancements

- [ ] User authentication and workflow sharing
- [ ] Workflow versioning and history
- [ ] More built-in node types (HTTP requests, database queries, etc.)
- [ ] Workflow scheduling and automation
- [ ] Real-time collaboration
- [ ] Workflow templates library
- [ ] Advanced error handling and retry logic
- [ ] Performance monitoring and metrics