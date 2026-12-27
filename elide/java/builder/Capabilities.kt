package elide.java.builder

/** What the selected Elide distribution supports. Probed once per JavaBuilder worker. */
data class Capabilities(
    val annotationProcessing: Boolean,
    val javacPlugins: Boolean,
    val nativeHeaders: Boolean = false,
) {
    companion object {
        val NONE = Capabilities(annotationProcessing = false, javacPlugins = false)

        fun parse(json: String, version: String = ""): Capabilities = Capabilities(
            annotationProcessing = flag(json, "javaAnnotationProcessing"),
            javacPlugins = flag(json, "javacPlugins"),
            nativeHeaders = supportsNativeHeaders(version),
        )

        private fun flag(json: String, key: String): Boolean =
            Regex("\"" + Regex.escape(key) + "\"\\s*:\\s*true").containsMatchIn(json)

        // javac --capabilities has no field for -h. Before 1.6.4 it was parsed as Elide's help
        // option even after "--" (elide-dev/runtime#2954). Unknown distributions stay conservative.
        private fun supportsNativeHeaders(version: String): Boolean {
            val release = version.trim().substringBefore('+')
            val parts = release.substringBefore('-').split('.')
            if (parts.size != 3) return false
            val (major, minor, patch) = parts.map { it.toIntOrNull() ?: return false }
            return when {
                major != 1 -> major > 1
                minor != 6 -> minor > 6
                else -> patch > 4 || (patch == 4 && '-' !in release)
            }
        }

        private fun query(vararg command: String): String = try {
            val p = ProcessBuilder(*command).redirectErrorStream(true).start()
            val out = p.inputStream.bufferedReader().readText()
            if (p.waitFor() == 0) out else ""
        } catch (e: Exception) {
            ""
        }

        fun probe(elide: String): Capabilities =
            parse(query(elide, "javac", "--capabilities"), query(elide, "--version"))
    }
}
