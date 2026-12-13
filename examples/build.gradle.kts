import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    kotlin("jvm") version "2.4.21"
    java
}

group = "tests"
version = "1.0"

repositories {
    mavenCentral()
}

kotlin {
    jvmToolchain(27)
    // Kotlin 2.4 supports JVM bytecode up to Java 26.
    compilerOptions.jvmTarget.set(JvmTarget.JVM_26)
}

tasks.withType<JavaCompile>().configureEach {
    options.release.set(26)
}

sourceSets {
    main {
        kotlin {
            srcDirs("src/main/kotlin")
        }
        java {
            srcDirs("src/main/java")
        }
    }
}
