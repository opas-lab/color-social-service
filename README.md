# Scocial Service

## 1. Main Features
   
    1:User online_offline management. You can set the regular cleanup time for offline users in online.heart_beat of config.yaml.
    2:WebSocket connection management.
    3:User's friend management.
   ![example](./images/friend.png)
   
## 2Quick Start
### 1.  Copy config_template.yaml and rename it to config.yaml, then fill in your own configuration.
    Complete the configuration information:
    URI format: postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}
**Note**：Please create your own database first. When running for the first time, if create_all is set to True, the required tables will be created automatically.
### 2. Install Dependencies
 1.Taking Anaconda as an example, enter the social-service directory in the terminal and create an environment named social-env with Python version 3.13:
    ```
    conda create -n social-env python=3.13 -y
    ```
 2. Activate the environment (the environment name is the same as the one when created)
    ```
    conda activate social-env
    ```
 3. Install dependencies using Alibaba Cloud mirror source
    ```
    pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
    ```
### 4. Start the Service
```
python app.py --port 5003
```

### After starting the service, you can log in to the URL: http://127.0.0.1:5002/docs# for API debugging
![example](./images/social.png)



