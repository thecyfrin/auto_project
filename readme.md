# Python script to create flutter projects automatically using get_cli


## run using python venv(Virtual environment) to bypass system installation of pip packages

## Steps to run the script after Setup 

   #### Open project_dir terminal
        - Open powershell as admin
        - Go to project directory of auto_project 
        - Or you can open VS Code as admin and open the auto_project directory

### For Windows

 #### Start virtual environment
``` 
.\venv\Scripts\activate 
```
#### Run the script
```
python3 project_win.py
```


### For mac
 #### Start virtual environment
 ```
source venv/bin/activate
 ```

  #### Run the script
```
python3 project_mac.py
```


## For mac (Setup Process)
* Change the directories in project_win.py
 - change WORKING_DIR to the folder where you want to create the projects
 - change flutter_bin_path to the folder where your flutter bin is. keep the flutter.bat at last
 - change get_cli_path to the folder where your pub cache are stored 
* Install python3
* Create the virtual env in auto_project directory
```
python3 -m venv venv
```


## For windows (Setup Process)
* Change the directories in project_win.py
 - change WORKING_DIR to the folder where you want to create the projects
 - change flutter_bin_path to the folder where your flutter bin is. keep the flutter.bat at last
 - change get_cli_path to the folder where your pub cache are stored 

* First check if python is installed 
```
python --version
```
   - if not install python by running 
   ```
   python
   ```

* Run the powershell in admin mode
* go to auto_project directory or open the folder in VS Code (admin mode)
* run command 
``` 
python3 -m venv venv
```

* allow the venv script to run permanently
```
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser 
```

* Upgrade setup tools 
```
pip install --upgrade setuptools
```

* install packages: 
```
pip install wexpect
``` 

Run the script following the first command