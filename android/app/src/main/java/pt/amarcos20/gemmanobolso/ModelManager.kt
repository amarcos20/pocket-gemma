package pt.amarcos20.gemmanobolso

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest

/**
 * Gere o ciclo de vida do ficheiro do modelo (.litertlm), separado do APK.
 *
 * O modelo nunca vive dentro do APK: é descarregado para o armazenamento
 * interno, verificado por SHA-256 e ativado de forma atómica. A versão
 * anterior fica guardada para rollback.
 */
class ModelManager(context: Context) {

    private val modelsDir = File(context.filesDir, "models").apply { mkdirs() }
    val activeModel: File get() = File(modelsDir, "model.litertlm")
    private val previousModel: File get() = File(modelsDir, "model.prev.litertlm")
    private val tempModel: File get() = File(modelsDir, "model.download")
    private val stateFile: File get() = File(modelsDir, "model-state.json")

    data class Manifest(
        val modelVersion: String,
        val modelUrl: String,
        val sha256: String,
        val sizeBytes: Long,
        val minAppVersion: String,
        val latestAppVersion: String,
        val apkUrl: String,
    )

    fun installedVersion(): String? =
        if (activeModel.exists() && stateFile.exists()) {
            runCatching { JSONObject(stateFile.readText()).optString("modelVersion") }.getOrNull()
        } else null

    fun hasModel(): Boolean = activeModel.exists() && activeModel.length() > 0

    suspend fun fetchManifest(): Manifest = withContext(Dispatchers.IO) {
        val text = URL(MANIFEST_URL).readText()
        val json = JSONObject(text)
        Manifest(
            modelVersion = json.optString("modelVersion"),
            modelUrl = json.optString("modelUrl"),
            sha256 = json.optString("sha256"),
            sizeBytes = json.optLong("sizeBytes", -1),
            minAppVersion = json.optString("minAppVersion"),
            latestAppVersion = json.optString("latestAppVersion"),
            apkUrl = json.optString("apkUrl"),
        )
    }

    /** Descarrega, verifica e ativa um novo modelo. Devolve a versão ativada. */
    suspend fun downloadAndActivate(
        manifest: Manifest,
        onProgress: (downloaded: Long, total: Long) -> Unit,
    ): String = withContext(Dispatchers.IO) {
        download(manifest.modelUrl, tempModel, onProgress)
        // O tamanho declarado apanha downloads truncados de imediato, antes de calcular o hash (que demora).
        if (manifest.sizeBytes > 0) {
            check(tempModel.length() == manifest.sizeBytes) {
                "Tamanho inesperado (${tempModel.length()} em vez de ${manifest.sizeBytes} bytes); download rejeitado."
            }
        }
        if (manifest.sha256.isNotBlank()) {
            val digest = sha256(tempModel)
            check(digest.equals(manifest.sha256, ignoreCase = true)) {
                "SHA-256 não corresponde ao manifesto; download rejeitado."
            }
        }
        // Ativação atómica: guardar o atual como rollback e promover o novo.
        if (activeModel.exists()) {
            previousModel.delete()
            check(activeModel.renameTo(previousModel)) { "Falha ao guardar modelo anterior." }
        }
        if (!tempModel.renameTo(activeModel)) {
            // Não deixar a app sem modelo: repor o anterior se a promoção falhar.
            if (!activeModel.exists() && previousModel.exists()) previousModel.renameTo(activeModel)
            error("Falha ao ativar o novo modelo.")
        }
        stateFile.writeText(
            JSONObject()
                .put("modelVersion", manifest.modelVersion)
                .put("sha256", manifest.sha256)
                .toString()
        )
        manifest.modelVersion
    }

    /** Volta ao modelo anterior, se existir. */
    fun rollback(): Boolean {
        if (!previousModel.exists()) return false
        activeModel.delete()
        return previousModel.renameTo(activeModel)
    }

    private fun download(url: String, destino: File, onProgress: (Long, Long) -> Unit) {
        val connection = URL(url).openConnection() as HttpURLConnection
        connection.instanceFollowRedirects = true
        connection.connectTimeout = 30_000
        connection.readTimeout = 60_000
        connection.connect()
        check(connection.responseCode in 200..299) { "HTTP ${connection.responseCode} ao descarregar o modelo." }
        val total = connection.contentLengthLong
        connection.inputStream.use { input ->
            destino.outputStream().use { output ->
                val buffer = ByteArray(256 * 1024)
                var downloaded = 0L
                while (true) {
                    val read = input.read(buffer)
                    if (read < 0) break
                    output.write(buffer, 0, read)
                    downloaded += read
                    onProgress(downloaded, total)
                }
            }
        }
    }

    private fun sha256(file: File): String {
        val digest = MessageDigest.getInstance("SHA-256")
        file.inputStream().use { input ->
            val buffer = ByteArray(256 * 1024)
            while (true) {
                val read = input.read(buffer)
                if (read < 0) break
                digest.update(buffer, 0, read)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) }
    }

    companion object {
        // Manifesto público com a versão atual do modelo e da app.
        // Ver docs/app.md: o manifesto e o modelo vivem fora do APK.
        const val MANIFEST_URL =
            "https://huggingface.co/afonsomarcos20/gemma-no-bolso/resolve/main/model-manifest.json"
    }
}
