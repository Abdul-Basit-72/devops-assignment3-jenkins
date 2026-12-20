pipeline {
    agent { label 'fa23-bse-042-linux' }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '30'))
    }

    triggers {
        pollSCM('* * * * *')
    }

    environment {
        REPORT_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --pretty=format:"Commit: %H%nAuthor: %an%nMessage: %s"'
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "Job name     : $JOB_NAME"
                    echo "Build number : $BUILD_NUMBER"
                    echo "Agent name   : $NODE_NAME"
                    echo "Agent host   : $(hostname)"
                    echo "Workspace    : $WORKSPACE"
                    python3 --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --quiet --upgrade pip
                    pip install --quiet -r requirements.txt
                    pip list
                '''
            }
        }

        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        mkdir -p reports
                        . venv/bin/activate
                        python -m pytest -v --junitxml=reports/junit.xml
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    . venv/bin/activate
                    python scripts/generate_report.py reports/junit.xml reports/test-report.json
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                junit allowEmptyResults: true, testResults: 'reports/junit.xml'
                archiveArtifacts artifacts: 'reports/**', fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    . venv/bin/activate
                    python scripts/send_report.py reports/test-report.json "$REPORT_URL"
                '''
            }
        }
    }

    post {
        always {
            echo "Build #${env.BUILD_NUMBER} finished with result: ${currentBuild.currentResult}"
        }
    }
}
