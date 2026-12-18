// SPDX-License-Identifier: Apache-2.0
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.stream.Collectors;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import java.util.zip.ZipOutputStream;
import org.jacoco.core.instr.Instrumenter;
import org.jacoco.core.runtime.OfflineInstrumentationAccessGenerator;

/** Emit the offline class probes and original bytecode expected by Bazel's JaCoCo runner. */
class InstrumentCoverage {
    private static void write(ZipOutputStream out, String name, byte[] content) throws IOException {
        ZipEntry entry = new ZipEntry(name);
        entry.setTimeLocal(java.time.LocalDateTime.of(1980, 1, 1, 0, 0));
        out.putNextEntry(entry);
        out.write(content);
        out.closeEntry();
    }

    public static void main(String[] args) throws IOException {
        var instrumenter = new Instrumenter(new OfflineInstrumentationAccessGenerator());
        var excluded = List.of(args).subList(3, args.length).stream()
                .map(pkg -> pkg.replace('.', '/') + "/").collect(Collectors.toList());
        try (var in = new ZipFile(args[0]);
             var out = new ZipOutputStream(Files.newOutputStream(Path.of(args[1])))) {
            var entries = in.entries();
            while (entries.hasMoreElements()) {
                var entry = entries.nextElement();
                String name = entry.getName();
                byte[] bytes;
                try (var stream = in.getInputStream(entry)) {
                    bytes = stream.readAllBytes();
                }
                if (name.endsWith(".class") && !name.endsWith("module-info.class")
                        && excluded.stream().noneMatch(name::startsWith)) {
                    write(out, name + ".uninstrumented", bytes);
                    bytes = instrumenter.instrument(bytes, name);
                }
                write(out, name, bytes);
            }
            write(out, "META-INF/elide-paths-for-coverage.txt", Files.readAllBytes(Path.of(args[2])));
        }
    }
}
