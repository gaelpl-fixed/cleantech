package pl.cleantech.app

import android.content.Context
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.ExistingWorkPolicy
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import java.util.concurrent.TimeUnit

object ServiceReminderScheduler {
    fun schedule(context: Context) {
        val manager = WorkManager.getInstance(context)
        manager.enqueueUniqueWork("aml-service-reminders-first-run", ExistingWorkPolicy.KEEP, OneTimeWorkRequestBuilder<ServiceReminderWorker>().build())
        val request = PeriodicWorkRequestBuilder<ServiceReminderWorker>(24, TimeUnit.HOURS).build()
        manager.enqueueUniquePeriodicWork("aml-service-reminders", ExistingPeriodicWorkPolicy.UPDATE, request)
    }
}
