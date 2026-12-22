#!/usr/bin/env python3
from pathlib import Path
import re, sys

app = Path(sys.argv[1])
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
start = source.find("private suspend fun downloadOfficialMachineDocument(")
end_marker = "\n}\n\nprivate fun sameDiagramMachineId"
end = source.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("ALFA 4.00: OEM PDF downloader boundaries not found.")
new_function = r'''private suspend fun downloadOfficialMachineDocument(url: String, target: File): Long = withContext(Dispatchers.IO) {
    val parsed = URL(url)
    val allowedHosts = setOf(
        "cdn.numatic.com", "numatic.net.au", "numaticsupport.com", "c3.thirdlight.com",
        "nilfisk.com", "www.nilfisk.com", "tennantco.com", "www.tennantco.com",
        "taski.com", "www.taski.com", "nam.taski.com", "hako.pl", "www.hako.pl",
        "ipcworldwide.com", "www.ipcworldwide.com"
    )
    require(parsed.protocol.equals("https", true) && parsed.host.lowercase() in allowedHosts) {
        "Źródło dokumentu OEM spoza dozwolonej listy producentów."
    }
    val connection = (parsed.openConnection() as HttpURLConnection).apply {
        requestMethod = "GET"
        connectTimeout = 15000
        readTimeout = 30000
        instanceFollowRedirects = true
        setRequestProperty("User-Agent", "AML-CleanTech-by-GAEL/4.00 (Android app)")
    }
    val partial = File(target.parentFile, target.name + ".part")
    try {
        if (connection.responseCode !in 200..299) error("Serwer OEM zwrócił HTTP " + connection.responseCode + ".")
        // Redirects are followed by HttpURLConnection; validate the final destination too.
        val finalUrl = connection.url
        require(finalUrl.protocol.equals("https", true) && finalUrl.host.lowercase() in allowedHosts) {
            "Serwer OEM przekierował pobieranie poza dozwoloną listę producentów."
        }
        target.parentFile?.mkdirs()
        var total = 0L
        connection.inputStream.use { input ->
            FileOutputStream(partial).use { output ->
                val buffer = ByteArray(8192)
                while (true) {
                    val count = input.read(buffer)
                    if (count < 0) break
                    total += count
                    require(total <= 30L * 1024L * 1024L) { "Dokument przekracza limit 30 MB." }
                    output.write(buffer, 0, count)
                }
                output.fd.sync()
            }
        }
        require(total > 5L && partial.isFile) { "Pobrany dokument jest pusty." }
        partial.inputStream().use { input ->
            val header = ByteArray(5)
            var offset = 0
            while (offset < header.size) {
                val count = input.read(header, offset, header.size - offset)
                if (count < 0) break
                offset += count
            }
            require(offset == 5 && header.toString(Charsets.US_ASCII) == "%PDF-") {
                "Źródło nie zwróciło prawidłowego pliku PDF."
            }
        }
        if (target.exists() && !target.delete()) error("Nie można zastąpić poprzedniego pliku PDF.")
        if (!partial.renameTo(target)) error("Nie można zatwierdzić pobranego pliku PDF.")
        total
    } catch (error: Throwable) {
        partial.delete()
        throw error
    } finally {
        connection.disconnect()
    }
}'''
source = source[:start] + new_function + source[end + 2:]
if "ByteArrayOutputStream()" in source[start:start + len(new_function) + 100]:
    raise SystemExit("ALFA 4.00: in-memory PDF buffering remains.")
build = app / "app/build.gradle.kts"
b = build.read_text(encoding="utf-8")
b, n1 = re.subn(r"versionCode\s*=\s*131", "versionCode = 132", b, count=1)
b, n2 = re.subn(r'versionName\s*=\s*"3.99.0-alpha"', 'versionName = "4.00.0-alpha"', b, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit(f"ALFA 4.00: version anchors mismatch {n1}/{n2}.")
main.write_text(source, encoding="utf-8")
build.write_text(b, encoding="utf-8")
print("ALFA 4.00 applied: OEM PDFs stream to a temporary file with a 30 MiB cap; PDF signature is checked before atomic promotion; partial downloads are deleted on failure; version 132.")
