package pt.amarcos20.gemmanobolso

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                GemmaApp()
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun GemmaApp(viewModel: ChatViewModel = viewModel()) {
    val state by viewModel.state.collectAsState()
    val messages by viewModel.messages.collectAsState()
    val update by viewModel.updateAvailable.collectAsState()
    val context = LocalContext.current

    Scaffold(
        topBar = { TopAppBar(title = { Text("Gemma no Bolso") }) },
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            update?.let { manifest ->
                Text("Nova versão do modelo disponível: ${manifest.modelVersion}")
                Button(onClick = { viewModel.applyModelUpdate() }) {
                    Text("Atualizar modelo")
                }
                if (manifest.apkUrl.isNotBlank()) {
                    Button(onClick = {
                        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(manifest.apkUrl)))
                    }) {
                        Text("Ver atualização da app")
                    }
                }
            }

            when (val current = state) {
                AppState.SemModelo -> {
                    Text("Ainda não há modelo instalado. O modelo é descarregado uma vez e depois funciona offline.")
                    Button(onClick = { viewModel.downloadModel() }) {
                        Text("Descarregar modelo")
                    }
                }

                is AppState.ADescarregar -> {
                    Text("A descarregar o modelo…")
                    if (current.total > 0) {
                        LinearProgressIndicator(
                            progress = { current.downloaded.toFloat() / current.total },
                            modifier = Modifier.fillMaxWidth(),
                        )
                        Text("${current.downloaded / 1_000_000} MB de ${current.total / 1_000_000} MB")
                    } else {
                        LinearProgressIndicator(modifier = Modifier.fillMaxWidth())
                    }
                }

                AppState.ACarregar -> {
                    Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator()
                    }
                    Text("A carregar o modelo…")
                }

                is AppState.Erro -> {
                    Text("Algo correu mal: ${current.message}")
                    Button(onClick = { viewModel.downloadModel() }) {
                        Text("Tentar descarregar outra vez")
                    }
                }

                is AppState.Pronto -> {
                    Text("Modelo: ${current.modelVersion ?: "instalado"}")
                    LazyColumn(
                        modifier = Modifier.weight(1f),
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        items(messages) { message ->
                            Text(
                                text = if (message.fromUser) "Tu: ${message.text}" else "Gemma: ${message.text}",
                                modifier = Modifier.fillMaxWidth(),
                            )
                        }
                    }
                    var input by remember { mutableStateOf("") }
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        OutlinedTextField(
                            value = input,
                            onValueChange = { input = it },
                            modifier = Modifier.weight(1f),
                            placeholder = { Text("Escreve uma mensagem…") },
                        )
                        Button(onClick = {
                            viewModel.send(input)
                            input = ""
                        }) {
                            Text("Enviar")
                        }
                    }
                }
            }
        }
    }
}
