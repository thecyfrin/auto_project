# Python script to create flutter projects automatically using get_cli


## run using python venv(Virtual environment) to bypass system installation of pip packages

#
* Change the directories in project_win.py
 * change WORKING_DIR to the folder where you want to create the projects
 * change flutter_bin_path to the folder where your flutter bin is. keep the flutter.bat at last
 * change get_cli_path to the folder where your pub cache are stored 

* First check if python is installed
```python --version```

*if not install python
```python```

* go to auto_project directory
* run command 
```  python3 -m venv venv ```
* then run the powershell in admin mode
* allow the venv script to run permanently
``` Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser ```

*run ``` pip install --upgrade setuptools ```

* install packages: ``` pip install <package_name> ``` 
necessary packages:
    1. wexpect

finally run the script from the script directory or open the folder in VS code:
command 1: ```.\venv\Scripts\activate ```
command 2" ``` python3 project_win.py ```

```
python3 -m venv venv
python auto_project.py
```