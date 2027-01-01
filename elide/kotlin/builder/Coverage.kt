package elide.kotlin.builder

import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.time.LocalDateTime
import java.util.zip.ZipEntry
import java.util.zip.ZipFile
import java.util.zip.ZipOutputStream
import org.jacoco.core.instr.Instrumenter
import org.jacoco.core.runtime.OfflineInstrumentationAccessGenerator

/** Instrument only the runtime jar. The ABI and jdeps must describe the original compile. */
object Coverage {
    fun instrument(jar: File, sources: List<String>) {
        instrument(jar, jar.name + "-paths-for-coverage.txt", sources.joinToString("\n", postfix = "\n").toByteArray())
    }

    fun instrument(jar: File, manifest: String, paths: ByteArray) {
        val instrumenter = Instrumenter(OfflineInstrumentationAccessGenerator())
        val temp = Files.createTempFile(jar.absoluteFile.parentFile.toPath(), "jacoco-", ".jar")
        try {
            ZipFile(jar).use { input ->
                ZipOutputStream(Files.newOutputStream(temp).buffered()).use { output ->
                    fun write(name: String, data: ByteArray) {
                        val entry = ZipEntry(name)
                        entry.setTimeLocal(LocalDateTime.of(2010, 1, 1, 0, 0))
                        output.putNextEntry(entry)
                        output.write(data)
                        output.closeEntry()
                    }
                    for (entry in input.entries()) {
                        val bytes = input.getInputStream(entry).use { it.readBytes() }
                        if (entry.name.endsWith(".class")) {
                            write(entry.name, instrumenter.instrument(bytes, entry.name))
                            write(entry.name + ".uninstrumented", bytes)
                        } else {
                            write(entry.name, bytes)
                        }
                    }
                    write(manifest, paths)
                }
            }
            Files.move(temp, jar.toPath(), StandardCopyOption.REPLACE_EXISTING)
        } finally {
            Files.deleteIfExists(temp)
        }
    }
}
