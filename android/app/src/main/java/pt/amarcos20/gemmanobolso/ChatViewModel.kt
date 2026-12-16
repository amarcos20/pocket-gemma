package pt.amarcos20.gemmanobolso

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class ChatMessage(val fromUser: Boolean, val text: String)

sealed interface AppState {
    data object SemModelo : AppState
    data class ADescarregar(val downloaded: Long, val total: Long) : AppState
    data object ACarregar : AppState
    data class Pronto(val modelVersion: String?) : AppState
    data class Erro(val message: String) : AppState
}

class ChatViewModel(application: Application) : AndroidViewModel(application) {

    private val modelManager = ModelManager(application)
    private var engine: GemmaEngine? = null

    private val _state = MutableStateFlow<AppState>(AppState.ACarregar)
    val state: StateFlow<AppState> = _state

    private val _messages = MutableStateFlow<List<ChatMessage>>(emptyList())
    val messages: StateFlow<List<ChatMessage>> = _messages

    private val _generating = MutableStateFlow(false)
    val generating: StateFlow<Boolean> = _generating

    private val _updateAvailable = MutableStateFlow<ModelManager.Manifest?>(null)
    val updateAvailable: StateFlow<ModelManager.Manifest?> = _updateAvailable

    init {
        viewModelScope.launch {
            if (modelManager.hasModel()) {
                startEngine()
            } else {
                _state.value = AppState.SemModelo
            }
            checkForUpdates()
        }
    }

    fun downloadModel() {
        viewModelScope.launch {
            runCatching {
                val manifest = modelManager.fetchManifest()
                _state.value = AppState.ADescarregar(0, manifest.sizeBytes)
                modelManager.downloadAndActivate(manifest) { downloaded, total ->
                    _state.value = AppState.ADescarregar(downloaded, total)
                }
                startEngine()
            }.onFailure { error ->
                _state.value = AppState.Erro(error.message ?: "Falha ao descarregar o modelo.")
            }
        }
    }

    fun checkForUpdates() {
        viewModelScope.launch {
            runCatching { modelManager.fetchManifest() }
                .onSuccess { manifest ->
                    val installed = modelManager.installedVersion()
                    if (installed != null && manifest.modelVersion != installed) {
                        _updateAvailable.value = manifest
                    }
                }
        }
    }

    fun applyModelUpdate() {
        val manifest = _updateAvailable.value ?: return
        viewModelScope.launch {
            runCatching {
                engine?.close()
                engine = null
                _state.value = AppState.ADescarregar(0, manifest.sizeBytes)
                modelManager.downloadAndActivate(manifest) { downloaded, total ->
                    _state.value = AppState.ADescarregar(downloaded, total)
                }
                _updateAvailable.value = null
                startEngine()
            }.onFailure { error ->
                modelManager.rollback()
                _state.value = AppState.Erro(error.message ?: "Falha ao atualizar o modelo.")
            }
        }
    }

    fun send(text: String) {
        val clean = text.trim()
        if (clean.isEmpty() || _generating.value) return
        val currentEngine = engine ?: return
        _generating.value = true
        _messages.update { it + ChatMessage(fromUser = true, text = clean) + ChatMessage(false, "") }
        viewModelScope.launch {
            runCatching {
                currentEngine.send(clean).collect { chunk ->
                    _messages.update { list ->
                        list.dropLast(1) + ChatMessage(false, list.last().text + chunk)
                    }
                }
            }.onFailure { error ->
                _messages.update { list ->
                    list.dropLast(1) + ChatMessage(false, "Erro: ${error.message}")
                }
            }
            _generating.value = false
        }
    }

    /** Começa uma conversa nova: o modelo deixa de ver o contexto da anterior. */
    fun newChat() {
        if (_generating.value) return
        viewModelScope.launch {
            engine?.resetConversation()
            _messages.value = emptyList()
        }
    }

    private suspend fun startEngine() {
        _state.value = AppState.ACarregar
        runCatching {
            val created = GemmaEngine(getApplication(), modelManager.activeModel.absolutePath)
            created.initialize()
            engine = created
            _state.value = AppState.Pronto(modelManager.installedVersion())
        }.onFailure { error ->
            _state.value = AppState.Erro(error.message ?: "Falha ao carregar o modelo.")
        }
    }

    override fun onCleared() {
        viewModelScope.launch { engine?.close() }
        super.onCleared()
    }
}
