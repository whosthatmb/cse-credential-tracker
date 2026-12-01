pipeline {
    agent any
    parameters {
        string(
            name: 'CI_TEST_DIR',
            defaultValue: '/home/uwe/cse-credential-tracker/ci-cd/test-environment',
            description: 'Absolute test environment path on the Docker host'
        )
    }

    options {
        disableConcurrentBuilds()
        timestamps()
    }

    environment {
        VERIFY_URL = 'https://localhost:8443'
        VERIFY_CERT = '/var/jenkins_home/ci-test.crt'
        VERIFY_CONNECT_TO = 'localhost:8443:credential-tracker-ci-nginx-1:8443'
        VERIFY_PROJECT = 'credential-tracker-ci'
        VERIFY_COMPOSE_FILE = "${WORKSPACE}/ci-cd/docker-compose.test.yml"
        DOCKER_BUILDKIT = '0'
    }

    stages {

        stage('Checkout from GitHub') {
            steps {
                git branch: 'infra-hardening',
                    credentialsId: 'github-credential-tracker',
                    url: 'git@github.com:whosthatmb/cse-credential-tracker.git'

                echo 'PASS: GitHub checkout successful'
            }
        }

        stage('Validate Configuration') {
            steps {
                dir('Application_1') {
                    sh '''
                        test -f docker-compose.yml
                        test -f flask_dockerfile
                        test -f nginx_dockerfile

                        docker compose config --quiet

                        docker compose -p "$VERIFY_PROJECT" \
                          -f "$VERIFY_COMPOSE_FILE" config --quiet
                    '''
                }

                echo 'PASS: Configuration validated'
            }
        }

        stage('Build Docker Images') {
            steps {
                dir('Application_1') {
                    sh '''
                        docker compose -p "$VERIFY_PROJECT" build
                    '''
                }

                echo 'PASS: Docker images built'
            }
        }

        stage('Deploy Test Environment') {
            steps {
                sh '''
                    docker compose -p "$VERIFY_PROJECT" \
                      -f "$VERIFY_COMPOSE_FILE" \
                      up -d --force-recreate --no-build

                    docker compose -p "$VERIFY_PROJECT" \
                      -f "$VERIFY_COMPOSE_FILE" ps
                '''

                echo 'PASS: Test containers deployed'
            }
        }

        stage('HTTPS Health Check') {
            steps {
                sh '''
                    for attempt in $(seq 1 15); do
                        if curl -fsS \
                          --cacert "$VERIFY_CERT" \
                          --connect-to "$VERIFY_CONNECT_TO" \
                          --max-time 5 "$VERIFY_URL" \
                          > /dev/null; then

                            echo "PASS: HTTPS application available"
                            exit 0
                        fi

                        sleep 2
                    done

                    echo "FAIL: Application unavailable"
                    exit 1
                '''
            }
        }

        stage('Automated Security Verification') {
            steps {
                dir('Application_1') {
                    sh '''

                        bash verify-security.sh
                    '''
                }

                echo 'PASS: All security checks passed'
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: CI/CD security pipeline completed'
        }

        failure {
            echo 'FAILURE: Review failed pipeline stage'
        }

        always {
            echo 'Pipeline execution finished'
        }
    }
}
