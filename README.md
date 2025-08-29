# Code Documentation Visualizer

A powerful web application that transforms Python code into interactive visualizations, helping developers understand code structure and track documentation coverage.

## 🚀 Features

- **Interactive Code Visualization**: Generate beautiful D3.js visualizations of your Python code structure
- **Documentation Coverage Analysis**: Track and analyze documentation coverage across your codebase
- **AST-Based Parsing**: Deep analysis using Python's Abstract Syntax Trees
- **Multiple Input Methods**: Upload files or analyze entire directories
- **Real-time Metrics**: Get instant feedback on code complexity and documentation quality
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## 🛠️ Tech Stack

- **Backend**: Python, Flask, AST parsing
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Visualization**: D3.js
- **File Processing**: Python's built-in AST module

## 🚀 Quick Start

### 1. Clone the Repository

git clone https://github.com/snehaagarwalll/code-documentation-visualizer.git
cd code-documentation-visualizer


### 2. Set Up Virtual Environment

Create virtual environment
python -m venv venv

Activate virtual environment
On Windows:
venv\Scripts\activate

On macOS/Linux:
source venv/bin/activate


### 3. Install Dependencies

pip install -r requirements.txt


### 4. Run the Application

python app.py


The application will start on `http://localhost:5000`

## 📱 Usage

1. **Upload Files**: Navigate to the Upload page and select Python files
2. **Directory Analysis**: Enter a path to analyze an entire project directory
3. **View Results**: Explore the interactive visualization and detailed metrics

## 🎯 Understanding the Visualization

- **Blue Circles**: Files
- **Red Circles**: Classes
- **Green Circles**: Functions
- **Orange Circles**: Methods
- **Solid Lines**: Contains relationships
- **Dashed Lines**: Undocumented items

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- Sneha Agarwal - [snehaagarwalll](https://github.com/snehaagarwalll)

## 🙏 Acknowledgments

- Python AST module for code parsing capabilities
- D3.js for powerful data visualization
- Bootstrap for responsive UI components
- Flask for the web framework
