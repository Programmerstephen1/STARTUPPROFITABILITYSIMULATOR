import os

# Define the structure
structure = {
    "src": [
        "main.py",
        "webapp.py", 
        "simulator.py",
        "scenarios.py",
        "api.py",
        "plot.py",
        "run_from_config.py",
        "__init__.py"
    ],
    "src/static": ["style.css"],
    "src/templates": ["simulator.html"], # You already have this
    "tests": [
        "test_simulator.py",
        "test_webapp.py",
        "test_scenarios.py"
    ],
    "scenarios": [],
    "configs": [],
    ".": [ # Root directory
        "Dockerfile",
        "docker-compose.yml",
        "requirements.txt",
        "README.md"
    ]
}

def create_structure():
    base_dir = os.getcwd()
    print(f"Building project structure in: {base_dir}")

    for folder, files in structure.items():
        # Create folder path
        if folder != ".":
            path = os.path.join(base_dir, folder)
            os.makedirs(path, exist_ok=True)
            print(f"📂 Created: {folder}/")
        else:
            path = base_dir

        # Create empty files if they don't exist
        for file in files:
            file_path = os.path.join(path, file)
            if not os.path.exists(file_path):
                with open(file_path, 'w') as f:
                    # Add a tiny comment so file isn't totally empty
                    f.write(f"# {file} - Auto-generated\n")
                print(f"   📄 Created: {file}")
            else:
                print(f"   ⚠️ Exists (Skipped): {file}")

    print("\n✅ Structure build complete!")

if __name__ == "__main__":
    create_structure()