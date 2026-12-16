package pt.amarcos20.gemmanobolso

import android.content.Context
import com.google.ai.edge.litertlm.Backend
import com.google.ai.edge.litertlm.Contents
import com.google.ai.edge.litertlm.Conversation
import com.google.ai.edge.litertlm.ConversationConfig
import com.google.ai.edge.litertlm.Engine
import com.google.ai.edge.litertlm.EngineConfig
import com.google.ai.edge.litertlm.SamplerConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

/**
 * Dono único do Engine e da Conversation do LiteRT-LM.
 *
 * A inicialização bloqueia durante segundos: corre sempre fora da thread
 * principal. Tenta GPU primeiro e cai para CPU se o backend falhar.
 */
class GemmaEngine(private val context: Context, private val modelPath: String) {

    private val mutex = Mutex()
    private var engine: Engine? = null
    private var conversation: Conversation? = null

    suspend fun initialize() = mutex.withLock {
        if (engine != null) return@withLock
        withContext(Dispatchers.Default) {
            // CPU apenas: no Mali (Dimensity 8350) o motor GPU cria mas
// falha ao executar ("Failed to invoke the compiled model").            
            val created = createEngine(Backend.CPU())
            engine = created
            conversation = created.createConversation(conversationConfig())
        }
    }

    private fun createEngine(backend: Backend): Engine {
        val config = EngineConfig(
            modelPath = modelPath,
            backend = backend,
            maxNumTokens = 2048,
            cacheDir = context.cacheDir.path,
        )
        return Engine(config).also { it.initialize() }
    }

    private fun conversationConfig(): ConversationConfig = ConversationConfig(
        systemInstruction = Contents.of(
            "És o Pocket Gemma, um assistente pessoal que corre localmente no telemóvel. " +
                "Responde em português europeu, de forma clara e direta. " +
                "Se não souberes algo ou precisares de informação atual, diz isso honestamente."
        ),
        samplerConfig = SamplerConfig(topK = 40, topP = 0.95, temperature = 0.7),
    )

    /** Envia uma mensagem e emite a resposta em streaming. */
    fun send(text: String): Flow<String> = flow {
        val current = conversation ?: error("Motor ainda não inicializado.")
        current.sendMessageAsync(text).collect { message ->
            emit(message.toString())
        }
    }.flowOn(Dispatchers.Default)

    /** Fecha a conversa atual e abre outra com a mesma configuração (sem recarregar o modelo). */
    suspend fun resetConversation() = mutex.withLock {
        val current = engine ?: return@withLock
        withContext(Dispatchers.Default) {
            conversation?.close()
            conversation = current.createConversation(conversationConfig())
        }
    }

    suspend fun close() = mutex.withLock {
        conversation?.close()
        conversation = null
        engine?.close()
        engine = null
    }
}
