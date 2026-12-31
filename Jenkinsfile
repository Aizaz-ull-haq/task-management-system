// Jenkins pipeline with the 8 required stages.
// Every branch is tested. Only main is published and deployed.
// To roll back: main > Build with Parameters > enter an older image tag.
pipeline {
    agent any

    parameters {
        string(name: 'ROLLBACK_TAG', defaultValue: '', description: 'Leave empty for a normal build. To roll back, enter an older image tag.')
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    environment {
        IMAGE = 'aizazullhaq/task-management-system'
        RESOURCE_GROUP = 'rg-task-management'
        APP_NAME = 'tms-flask-bc4198'
        APP_URL = 'https://tms-flask-bc4198.azurewebsites.net'
        ROLLBACK = "${params.ROLLBACK_TAG ? params.ROLLBACK_TAG.trim() : ''}"
        // Keeps the Docker Hub and Azure sign-ins inside this build's workspace.
        DOCKER_CONFIG = "${WORKSPACE}/.docker-login"
        AZURE_CONFIG_DIR = "${WORKSPACE}/.azure-login"
    }

    stages {
        stage('Source Code Checkout') {
            steps {
                checkout scm
                script {
                    env.COMMIT = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                    env.TAG = env.ROLLBACK ?: "${env.COMMIT}-jenkins"
                    env.DEPLOY = 'false'
                    if (env.BRANCH_NAME == 'main') {
                        env.DEPLOY = env.ROLLBACK ? 'true' : sh(script: 'sh scripts/should_deploy.sh jenkins', returnStdout: true).trim()
                    }
                }
                echo "Commit: ${env.COMMIT}  Image tag: ${env.TAG}  Deploys: ${env.DEPLOY}"
            }
        }

        stage('Dependency Installation') {
            when { expression { !env.ROLLBACK } }
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --quiet --disable-pip-version-check -r requirements-dev.txt
                '''
            }
        }

        stage('Build') {
            when { expression { !env.ROLLBACK } }
            steps {
                sh '''
                    .venv/bin/python -m compileall -q app wsgi.py
                    .venv/bin/ruff check .
                '''
            }
        }

        stage('Testing') {
            when { expression { !env.ROLLBACK } }
            steps {
                sh '.venv/bin/python -m pytest -v --junitxml=test-results.xml'
            }
            post {
                always { junit 'test-results.xml' }
            }
        }

        stage('Docker Build') {
            when { expression { !env.ROLLBACK } }
            steps {
                sh 'docker build --build-arg APP_VERSION="$TAG" -t "$IMAGE:$TAG" .'
            }
        }

        stage('Image Publishing') {
            when { allOf { branch 'main'; expression { !env.ROLLBACK } } }
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'HUB_USER', passwordVariable: 'HUB_TOKEN')]) {
                    sh '''
                        echo "$HUB_TOKEN" | docker login --username "$HUB_USER" --password-stdin
                        docker push "$IMAGE:$TAG"
                    '''
                }
            }
        }

        stage('Deployment') {
            when { allOf { branch 'main'; expression { env.DEPLOY == 'true' } } }
            steps {
                withCredentials([
                    usernamePassword(credentialsId: 'azure-deployer', usernameVariable: 'AZ_CLIENT', passwordVariable: 'AZ_SECRET'),
                    string(credentialsId: 'azure-tenant', variable: 'AZ_TENANT')
                ]) {
                    sh '''
                        az login --service-principal --username "$AZ_CLIENT" --password="$AZ_SECRET" --tenant "$AZ_TENANT" --output none
                        sh scripts/deploy.sh "$IMAGE" "$TAG" "$RESOURCE_GROUP" "$APP_NAME"
                    '''
                }
            }
        }

        stage('Verification') {
            when { allOf { branch 'main'; expression { env.DEPLOY == 'true' } } }
            steps {
                sh 'sh scripts/verify.sh "$APP_URL" "$TAG"'
            }
        }
    }

    post {
        always {
            sh 'rm -rf .docker-login .azure-login'
        }
    }
}
