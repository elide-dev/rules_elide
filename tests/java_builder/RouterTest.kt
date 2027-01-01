package elide.java.builder

import java.nio.file.Files
import kotlin.test.Test
import kotlin.test.assertEquals

class RouterTest {
    private val plugins = Capabilities(annotationProcessing = true, javacPlugins = true)
    private val noPlugins = Capabilities(annotationProcessing = true, javacPlugins = false)

    private fun req(vararg extra: String) = Request.parse(listOf("--output", "a.jar", "--sources", "A.java") + extra)

    @Test fun jacocoUsesElideOnlyForSupportedRequests() {
        val path = "bin/a-paths-for-coverage.txt"
        val covered = req("--post_processor", "jacoco", path)
        assertEquals(path, covered.coverageManifest)
        assertEquals(Route.ELIDE, Router.decide(covered, plugins).route)
        assertEquals(Route.STOCK, Router.decide(req("--post_processor", "other", path), plugins).route)
        assertEquals(Route.STOCK, Router.decide(req("--post_processor", "jacoco"), plugins).route)
        assertEquals(Route.STOCK, Router.decide(req("--post_processor", "jacoco", path, "extra"), plugins).route)
    }

    @Test fun plainCompileUsesElide() {
        assertEquals(Route.ELIDE, Router.decide(req("--javacopts", "-g", "--"), noPlugins).route)
    }

    @Test fun errorProneWaitsForJavacPlugins() {
        val ep = req("--javacopts", "-XepDisableAllChecks", "--")
        assertEquals(Route.STOCK, Router.decide(ep, noPlugins).route)
        assertEquals(Route.ELIDE, Router.decide(ep, plugins).route)
        val nullaway = req("--processorpath", "nullaway.jar")
        assertEquals(Route.STOCK, Router.decide(nullaway, noPlugins).route)
        assertEquals(Route.ELIDE, Router.decide(nullaway, plugins).route)
    }

    @Test fun processorsAndUnknownFlagsUseStock() {
        val processors = req("--processors", "p.P", "--processorpath", "p.jar", "--generated_sources_output", "g.jar")
        assertEquals(Route.STOCK, Router.decide(processors, Capabilities.NONE).route)
        assertEquals(Route.ELIDE, Router.decide(processors, noPlugins).route)
        assertEquals(Route.STOCK, Router.decide(req("--generated_class_output", "c.jar"), plugins).route)
        assertEquals(Route.STOCK, Router.decide(req("--reduce_classpath_mode", "JAVABUILDER_REDUCED"), plugins).route)
        assertEquals(Route.ELIDE, Router.decide(req("--reduce_classpath_mode", "BAZEL_REDUCED"), plugins).route)
        assertEquals(Route.STOCK, Router.decide(req("--injecting_rule_kind", "x", "--unknown_flag"), plugins).route)
        assertEquals(Route.STOCK, Router.decide(req("--javacopts", "-h", "dir", "--"), plugins).route)
        assertEquals(Route.STOCK, Router.decide(req("--javacopts", "-J-Xmx1g", "--"), plugins).route)
    }

    @Test fun nativeHeadersFollowCompilerSupport() {
        val dir = Files.createTempDirectory("router")
        val native = dir.resolve("N.java").also { Files.writeString(it, "class N { native int f(); }") }
        val plain = dir.resolve("P.java").also { Files.writeString(it, "class P { int nativeCount() { return 0; } }") }
        val base = listOf("--output", "a.jar", "--native_header_output", "h.jar", "--sources")
        val modern = plugins.copy(nativeHeaders = true)
        val compiled = Request.parse(base + native.toString())
        val archived = req("--source_jars", "generated.srcjar", "--native_header_output", "h.jar")
        val generated = req("--processors", "p.P", "--native_header_output", "h.jar")
        for (request in listOf(compiled, archived, generated)) {
            assertEquals(Route.STOCK, Router.decide(request, plugins).route)
            assertEquals(Route.ELIDE, Router.decide(request, modern).route)
        }
        assertEquals(Route.ELIDE, Router.decide(Request.parse(base + plain.toString()), plugins).route)
        assertEquals(Route.STOCK, Router.decide(req("--javacopts", "-h", "user-dir", "--"), modern).route)
        dir.toFile().deleteRecursively()
    }

    @Test fun nativeHeadersRequireTheHelpFlagFix() {
        for (version in listOf("1.6.4", "1.6.4+abc", "1.7.0-rc.4+a98daf477\n", "1.10.0", "2.0.0")) {
            assertEquals(true, Capabilities.parse("{}", version).nativeHeaders, version)
        }
        for (version in listOf("", "unknown", "1.6.3+abc", "1.6.4-rc.1", "1.5.12", "0.9.0")) {
            assertEquals(false, Capabilities.parse("{}", version).nativeHeaders, version)
        }
    }

    @Test fun parsesCapabilities() {
        val caps = Capabilities.parse("""{"version": 1, "javaAnnotationProcessing": true, "javacPlugins": false}""")
        assertEquals(Capabilities(annotationProcessing = true, javacPlugins = false), caps)
        assertEquals(true, Capabilities.parse("""{"javacPlugins":true}""").javacPlugins)
    }
}
