pipeline {
    agent any
    options { timestamps() }
    triggers { pollSCM('H/2 * * * *') }
    stages {
        stage('Build') {
            steps {
                sh 'python3 -m venv .venv'
                sh '.venv/bin/pip install -r requirements.txt pytest'
                sh 'docker build -t ev3-app:${BUILD_NUMBER} .'
            }
        }
        stage('Test') {
            steps {
                sh '.venv/bin/pytest -v'
            }
        }
        stage('Deploy') {
            steps {
                sh 'docker rm -f app-prod || true'
                sh 'docker run -d --name app-prod --network ev3net -p 5000:5000 ev3-app:${BUILD_NUMBER}'
            }
        }
    }
}