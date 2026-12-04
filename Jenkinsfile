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
        stage('SAST - Bandit') {
            steps {
                sh 'mkdir -p reports'
                sh '.venv/bin/pip install -q bandit'
                sh '.venv/bin/bandit -r app.py -f json -o reports/bandit.json || true'
                catchError(buildResult: 'UNSTABLE', stageResult: 'UNSTABLE') {
                    sh '.venv/bin/bandit -r app.py'
                }
            }
        }
        stage('SCA - pip-audit') {
            steps {
                sh '.venv/bin/pip install -q pip-audit'
                sh '.venv/bin/pip-audit -r requirements.txt -f json -o reports/pip-audit.json || true'
                catchError(buildResult: 'UNSTABLE', stageResult: 'UNSTABLE') {
                    sh '.venv/bin/pip-audit -r requirements.txt'
                }
            }
        }
                stage('DAST - OWASP ZAP') {
            options { timeout(time: 20, unit: 'MINUTES') }
            steps {
                sh 'docker rm -f app-staging zap-scan || true'
                sh 'docker run -d --name app-staging --network ev3net ev3-app:${BUILD_NUMBER}'
                sh 'sleep 5'
                catchError(buildResult: 'UNSTABLE', stageResult: 'UNSTABLE') {
                    sh '''
                        docker run --name zap-scan --network ev3net zaproxy/zap-stable \
                          bash -c "mkdir -p /zap/wrk && zap-full-scan.py -t 'http://app-staging:5000/?input=prueba' -m 1 -r zap-report.html -J zap-report.json"
                    '''
                }
                sh 'mkdir -p reports'
                sh 'docker cp zap-scan:/zap/wrk/zap-report.html reports/zap-report.html || true'
                sh 'docker cp zap-scan:/zap/wrk/zap-report.json reports/zap-report.json || true'
            }
            post {
                always {
                    sh 'docker rm -f app-staging zap-scan || true'
                }
            }
        }
        stage('Deploy') {
            when { expression { currentBuild.currentResult == 'SUCCESS' } }
            steps {
                sh 'docker rm -f app-prod || true'
                sh 'docker run -d --name app-prod --network ev3net -p 5000:5000 ev3-app:${BUILD_NUMBER}'
            }
        }
    }
    post {
        always {
            archiveArtifacts artifacts: 'reports/*', allowEmptyArchive: true
        }
    }
}