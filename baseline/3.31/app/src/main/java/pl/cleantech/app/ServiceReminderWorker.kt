package pl.cleantech.app

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import java.time.LocalDate
import java.time.temporal.ChronoUnit

class ServiceReminderWorker(context: Context, params: WorkerParameters) : CoroutineWorker(context, params) {
    override suspend fun doWork(): Result {
        return try {
        if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(applicationContext, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return Result.success()
        val dao = CatalogDatabase.get(applicationContext).catalogDao()
        val states = dao.allMachineServiceStates()
        val machines = dao.allMachines().associateBy { it.machineId }
        val today = LocalDate.now()
        val due = states.mapNotNull { state ->
            val date = runCatching { LocalDate.parse(state.nextServiceDate) }.getOrNull()
            val days = date?.let { ChronoUnit.DAYS.between(today, it) }
            val dateDue = days != null && days <= 14
            val interval = state.serviceIntervalHours.toDoubleOrNull()
            val last = state.lastServiceHours.toDoubleOrNull()
            val current = state.currentMeterHours.toDoubleOrNull()
            val hoursDue = interval != null && interval > 0 && last != null && current != null && current >= last + interval
            val statusDue = state.status != "Sprawna"
            if (dateDue || hoursDue || statusDue) {
                val machine = machines[state.machineId]
                val label = machine?.let { "${it.brand} ${it.model}" } ?: state.machineId
                val reasons = listOfNotNull(
                    if (dateDue) when { days!! < 0 -> "przegląd po terminie o ${-days} dni"; days == 0L -> "przegląd dzisiaj"; else -> "przegląd za $days dni" } else null,
                    if (hoursDue) "osiągnięty interwał motogodzin" else null,
                    if (statusDue) "status: ${state.status}" else null
                )
                "$label: ${reasons.joinToString(", ")}"
            } else null
        }
        if (due.isNotEmpty()) {
            val manager = applicationContext.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            if (Build.VERSION.SDK_INT >= 26) manager.createNotificationChannel(NotificationChannel(CHANNEL_ID, "Przypomnienia serwisowe", NotificationManager.IMPORTANCE_DEFAULT))
            NotificationManagerCompat.from(applicationContext).notify(3301, NotificationCompat.Builder(applicationContext, CHANNEL_ID)
                .setSmallIcon(android.R.drawable.ic_dialog_info)
                .setContentTitle("AML CleanTech • przeglądy")
                .setContentText("Maszyny wymagające zaplanowania przeglądu: ${due.size}")
                .setStyle(NotificationCompat.BigTextStyle().bigText(due.take(8).joinToString("\n")))
                .setAutoCancel(true).build())
        }
        Result.success()
    } catch (_: SecurityException) { Result.success() } catch (_: Exception) { Result.retry() }
    }

    companion object { const val CHANNEL_ID = "aml_service_reminders" }
}
