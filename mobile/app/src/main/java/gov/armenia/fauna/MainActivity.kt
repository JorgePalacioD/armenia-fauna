package gov.armenia.fauna

import android.Manifest
import android.annotation.SuppressLint
import android.content.pm.PackageManager
import android.location.Location
import android.os.Bundle
import android.os.Looper
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.google.android.gms.location.LocationServices
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder

private data class AnimalItem(
    val id: String,
    val code: String,
    val name: String?,
    val species: String,
    val situation: String,
    val comuna: String?,
    val ageMonths: Int?,
    val photoUrl: String?
)

private class ApiClient {
    var token: String? = null

    fun request(path: String, method: String = "GET", body: JSONObject? = null, form: String? = null): Any? {
        val conn = URL(BuildConfig.API_URL + path).openConnection() as HttpURLConnection
        conn.requestMethod = method
        conn.connectTimeout = 15000
        conn.readTimeout = 15000
        token?.let { conn.setRequestProperty("Authorization", "Bearer $it") }
        body?.let {
            conn.setRequestProperty("Content-Type", "application/json")
            conn.doOutput = true
            OutputStreamWriter(conn.outputStream).use { w -> w.write(it.toString()) }
        }
        form?.let {
            conn.setRequestProperty("Content-Type", "application/x-www-form-urlencoded")
            conn.doOutput = true
            OutputStreamWriter(conn.outputStream).use { w -> w.write(it) }
        }
        val code = conn.responseCode
        val text = (if (code < 400) conn.inputStream else conn.errorStream)?.bufferedReader()?.use { it.readText() }
        conn.disconnect()
        if (code >= 400) {
            val detail = runCatching { JSONObject(text ?: "").opt("detail") }.getOrDefault(text)
            throw IllegalStateException(detail.toString())
        }
        return if (text.isNullOrBlank()) null else {
            val trimmed = text.trim()
            if (trimmed.startsWith("[")) JSONArray(trimmed) else JSONObject(trimmed)
        }
    }

    fun login(email: String, password: String) {
        val form = "username=" + URLEncoder.encode(email, "UTF-8") + "&password=" + URLEncoder.encode(password, "UTF-8")
        val res = request("/auth/login", "POST", form = form) as JSONObject
        token = res.getString("access_token")
    }

    fun listAnimals(): List<AnimalItem> {
        val arr = request("/animals/?limit=200") as JSONArray
        return (0 until arr.length()).map { i ->
            val o = arr.getJSONObject(i)
            AnimalItem(
                id = o.getString("id"),
                code = o.getString("code"),
                name = o.optString("name").ifBlank { null },
                species = o.getString("species"),
                situation = o.getString("situation"),
                comuna = o.optString("comuna").ifBlank { null },
                ageMonths = if (o.isNull("estimated_age_months")) null else o.getInt("estimated_age_months"),
                photoUrl = o.optString("photo_url").ifBlank { null }
            )
        }
    }

    fun createAnimal(payload: JSONObject) = request("/animals/", "POST", body = payload)
}

class MainActivity : ComponentActivity() {
    private val api = ApiClient()
    private val fused by lazy { LocationServices.getFusedLocationProviderClient(this) }
    private var onLocation: ((Double, Double) -> Unit)? = null

    private val permissionLauncher = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) fetchLocation()
    }

    @SuppressLint("MissingPermission")
    private fun fetchLocation() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED) {
            permissionLauncher.launch(Manifest.permission.ACCESS_FINE_LOCATION)
            return
        }
        fused.lastLocation.addOnSuccessListener { loc: Location? ->
            loc?.let { onLocation?.invoke(it.latitude, it.longitude) }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { FaunaApp(api, ::fetchLocation, { onLocation = it }) }
    }
}

@Composable
private fun FaunaApp(api: ApiClient, requestLocation: () -> Unit, setLocationCallback: ((Double, Double) -> Unit) -> Unit) {
    val scope = rememberCoroutineScope()
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var loggedIn by remember { mutableStateOf(api.token != null) }
    var animals by remember { mutableStateOf(listOf<AnimalItem>()) }
    var selected by remember { mutableStateOf<AnimalItem?>(null) }
    var showCreate by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var status by remember { mutableStateOf<String?>(null) }

    fun refresh() = scope.launch(Dispatchers.IO) {
        runCatching { api.listAnimals() }.onSuccess { animals = it }
            .onFailure { error = it.message }
    }

    LaunchedEffect(loggedIn) { if (loggedIn) refresh() }

    MaterialTheme {
        if (!loggedIn) {
            Column(Modifier.fillMaxSize().padding(24.dp), verticalArrangement = Arrangement.Center) {
                Text("Armenia Fauna Callejera", style = MaterialTheme.typography.headlineMedium)
                Spacer(Modifier.height(16.dp))
                OutlinedTextField(email, { email = it }, label = { Text("Correo") }, modifier = Modifier.fillMaxWidth())
                OutlinedTextField(password, { password = it }, label = { Text("Contraseña") },
                    visualTransformation = PasswordVisualTransformation(), modifier = Modifier.fillMaxWidth())
                Spacer(Modifier.height(16.dp))
                Button(onClick = {
                    scope.launch(Dispatchers.IO) {
                        runCatching { api.login(email, password) }.onSuccess { loggedIn = true }
                            .onFailure { error = it.message }
                    }
                }, modifier = Modifier.fillMaxWidth()) { Text("Ingresar") }
                error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            }
        } else {
            Column(Modifier.fillMaxSize().padding(16.dp)) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("Animales (${animals.size})", style = MaterialTheme.typography.titleLarge)
                    Row {
                        TextButton(onClick = { showCreate = true }) { Text("Nuevo") }
                        TextButton(onClick = { api.token = null; loggedIn = false; animals = emptyList() }) { Text("Salir") }
                    }
                }
                status?.let { Text(it, color = MaterialTheme.colorScheme.primary) }
                error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
                LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(animals) { a ->
                        Card(Modifier.fillMaxWidth().clickable { selected = a }) {
                            Column(Modifier.padding(12.dp)) {
                                Text("${a.name ?: "Sin nombre"} — ${a.code}", style = MaterialTheme.typography.titleMedium)
                                Text("${a.species} · ${a.situation} · ${a.comuna ?: "Sin comuna"} · ${a.ageMonths ?: "—"} meses")
                            }
                        }
                    }
                }
            }
        }

        selected?.let { a ->
            AlertDialog(onDismissRequest = { selected = null }, confirmButton = {
                TextButton(onClick = { selected = null }) { Text("Cerrar") }
            }, title = { Text("${a.name ?: "Animal"} (${a.code})") }, text = {
                Column {
                    Text("Especie: ${a.species}")
                    Text("Situación: ${a.situation}")
                    Text("Comuna: ${a.comuna ?: "—"}")
                    Text("Edad: ${a.ageMonths?.let { "$it mes(es)" } ?: "—"}")
                    Text("Foto: ${if (a.photoUrl != null) "Registrada" else "Sin foto"}")
                }
            })
        }

        if (showCreate) {
            CreateAnimalDialog(
                onDismiss = { showCreate = false },
                onSave = { payload ->
                    scope.launch(Dispatchers.IO) {
                        runCatching { api.createAnimal(payload) }
                            .onSuccess { showCreate = false; status = "Animal registrado"; refresh() }
                            .onFailure { error = it.message }
                    }
                },
                requestLocation = requestLocation,
                setLocationCallback = setLocationCallback
            )
        }
    }
}

@Composable
private fun CreateAnimalDialog(
    onDismiss: () -> Unit,
    onSave: (JSONObject) -> Unit,
    requestLocation: () -> Unit,
    setLocationCallback: ((Double, Double) -> Unit) -> Unit
) {
    var name by remember { mutableStateOf("") }
    var code by remember { mutableStateOf("") }
    var birthMonth by remember { mutableStateOf("") }
    var birthYear by remember { mutableStateOf("") }
    var lat by remember { mutableStateOf("") }
    var lon by remember { mutableStateOf("") }
    var comuna by remember { mutableStateOf("") }
    var species by remember { mutableStateOf("canino") }
    DisposableEffect(Unit) {
        setLocationCallback { la, lo -> lat = la.toString(); lon = lo.toString() }
        onDispose { setLocationCallback { _, _ -> } }
    }

    AlertDialog(onDismissRequest = onDismiss, confirmButton = {
        TextButton(onClick = {
            val payload = JSONObject().apply {
                put("species", species)
                if (name.isNotBlank()) put("name", name)
                if (code.isNotBlank()) put("code", code)
                if (comuna.isNotBlank()) put("comuna", comuna)
                if (lat.isNotBlank()) put("latitude", lat.toDouble())
                if (lon.isNotBlank()) put("longitude", lon.toDouble())
                val m = birthMonth.toIntOrNull()
                val y = birthYear.toIntOrNull()
                if (m != null && y != null) {
                    val now = java.util.Calendar.getInstance()
                    val age = (now.get(java.util.Calendar.YEAR) - y) * 12 + (now.get(java.util.Calendar.MONTH) + 1 - m)
                    if (age >= 0) put("estimated_age_months", age)
                }
            }
            onSave(payload)
        }) { Text("Guardar") }
    }, dismissButton = { TextButton(onClick = onDismiss) { Text("Cancelar") } },
        title = { Text("Registrar animal") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                OutlinedTextField(name, { name = it }, label = { Text("Nombre") })
                OutlinedTextField(code, { code = it }, label = { Text("Código (vacío = automático)") })
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(species, { species = it }, label = { Text("Especie") }, modifier = Modifier.weight(1f))
                    OutlinedTextField(comuna, { comuna = it }, label = { Text("Comuna") }, modifier = Modifier.weight(1f))
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(birthMonth, { birthMonth = it }, label = { Text("Mes nac.") }, modifier = Modifier.weight(1f))
                    OutlinedTextField(birthYear, { birthYear = it }, label = { Text("Año nac.") }, modifier = Modifier.weight(1f))
                }
                TextButton(onClick = requestLocation) { Text("📍 Usar mi ubicación") }
                Text("Lat: $lat  Lon: $lon", style = MaterialTheme.typography.bodySmall)
            }
        })
}
