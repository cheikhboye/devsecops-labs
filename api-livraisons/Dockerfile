# 1. L'atelier
FROM eclipse-temurin:21@sha256:a23dfdaf46f0fed2a5332565fe504fc02cfe0149ca68f6a58722ab96020cf68d AS build
WORKDIR /app
COPY .mvn/ .mvn/
COPY mvnw pom.xml ./
RUN ./mvnw -B dependency:go-offline
COPY src src/
RUN ./mvnw -B package -DskipTests

# 2. Le Java sur mesure
FROM eclipse-temurin:21-jdk-alpine@sha256:c07bb82e004a166b5d3d63b84ad70e2e822f228505e2e0c0b8dfdc2890d22f13 AS jre
RUN jlink \
    --add-modules java.base,java.logging,java.xml,java.naming,java.management,java.management.rmi,java.desktop,java.instrument,java.net.http,java.security.jgss,java.sql,jdk.crypto.ec,jdk.management,jdk.unsupported \
    --strip-java-debug-attributes --no-header-files --no-man-pages \
    --compress zip-6 --output /jre

# 3. La livraison
FROM alpine:3.23@sha256:469c9ea410b9215eaee7976ba6c0639039b444be8e5d638f7abbada189971eb2
COPY --from=jre /jre /opt/java
WORKDIR /app
COPY --from=build /app/target/*.jar app.jar
USER 10001:10001
HEALTHCHECK --interval=30s --timeout=3s --start-period=30s CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/actuator/health"]
ENTRYPOINT ["/opt/java/bin/java", "-jar", "app.jar"]
