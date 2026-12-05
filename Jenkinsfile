pipeline {
    agent any

    environment {
        IMAGE = "safae04/flask-cicd-app"
        TAG   = "${BUILD_NUMBER}"
    }

    stages {
        stage('1 - Récupérer le code') {
            steps {
                checkout scm
            }
        }

        stage('2 - Installer les dépendances') {
            steps {
                sh '''
                python3 -m venv venv
                . venv/bin/activate
                pip install -r requirements.txt
                '''
            }
        }

        stage('3 - Tests unitaires') {
            steps {
                sh '''
                . venv/bin/activate
                pytest -v
                '''
            }
        }

        stage('4 - Build image Docker') {
            steps {
                sh '''
                docker build -t $IMAGE:$TAG -t $IMAGE:latest .
                '''
            }
        }

        stage('5 - Push sur Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds',
                                                  usernameVariable: 'DH_USER',
                                                  passwordVariable: 'DH_PASS')]) {
                    sh '''
                    echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                    docker push $IMAGE:$TAG
                    docker push $IMAGE:latest
                    '''
                }
            }
        }

        stage('6 - Pull depuis Docker Hub') {
            steps {
                sh 'docker pull $IMAGE:$TAG'
            }
        }

        stage('7 - Déploiement') {
            steps {
                sh '''
                docker rm -f flask-app || true
                docker run -d --name flask-app -p 5000:5000 $IMAGE:$TAG
                '''
            }
        }

        stage('8 - Vérification') {
            steps {
                sh '''
                sleep 5
                docker exec flask-app python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/health').read().decode())"
                '''
            }
        }
    }

    post {
        success { echo 'Pipeline terminé avec succès !' }
        failure { echo 'Le pipeline a échoué.' }
    }
}