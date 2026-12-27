plugins {
    kotlin("jvm") version "2.1.10"
    application
}

group = "org.example"
version = "0.1.0"

repositories { mavenCentral() }

dependencies {
    implementation("com.fasterxml.jackson.module:jackson-module-kotlin:2.18.3")
    implementation("org.xerial:sqlite-jdbc:3.49.1.0")
    testImplementation(kotlin("test-junit5"))
    testImplementation("org.junit.jupiter:junit-jupiter:5.11.4")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher:1.11.4")
}

kotlin { jvmToolchain(17) }
application { mainClass.set("bot.MainKt") }
tasks.test { useJUnitPlatform() }
