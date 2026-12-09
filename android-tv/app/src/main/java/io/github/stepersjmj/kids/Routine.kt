package io.github.stepersjmj.kids

import android.app.ActivityOptions
import android.app.AlarmManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build
import org.json.JSONObject
import java.util.Calendar

/**
 * 아침 루틴 (v1.6).
 * 페이지(PC·폰에서 정해 드라이브로 동기화된 설정)가 KidsTV.setRoutine(json) 으로 넘겨주면 SharedPreferences 에 두고
 * 다음 시각에 AlarmManager 알람을 건다. 알람이 울리면 MainActivity 를 extra "routine" 과 함께 바로 띄우고(화면 켜기),
 * 페이지가 window.kidsTvRoutine() 으로 그 카테고리를 처음부터 재생한다.
 * json = {"on":true,"time":"07:30","days":[1,2,3,4,5],"cat":"페파"}  (days: 0=일 … 6=토, 비면 매일)
 * - 재부팅하면 알람이 사라지므로 BootReceiver 가 다시 건다.
 * - 안드로이드 10+ 는 백그라운드에서 화면을 띄우는 걸 막는데, 알람시계(setAlarmClock)의 Activity PendingIntent 는 허용되는 경우가 많다.
 *   안 뜨면 adb 로 "다른 앱 위에 표시" 를 허용: adb shell appops set io.github.stepersjmj.kids SYSTEM_ALERT_WINDOW allow
 */
object Routine {
    private const val REQ = 7301

    private fun prefs(ctx: Context) = ctx.getSharedPreferences("routine", Context.MODE_PRIVATE)

    /** 페이지에서 받은 설정을 저장하고 알람을 다시 건다 (같은 설정이면 알람만 다시 계산) */
    fun save(ctx: Context, json: String) {
        prefs(ctx).edit().putString("json", json).apply()
        schedule(ctx)
    }

    /** 다음 울릴 시각 (없으면 0) */
    fun nextAt(ctx: Context, now: Long = System.currentTimeMillis()): Long {
        val j = try { JSONObject(prefs(ctx).getString("json", null) ?: return 0) } catch (_: Exception) { return 0 }
        if (!j.optBoolean("on")) return 0
        val m = Regex("""^(\d{1,2}):(\d{2})$""").find(j.optString("time")) ?: return 0
        val h = m.groupValues[1].toInt(); val min = m.groupValues[2].toInt()
        val arr = j.optJSONArray("days")
        val days = (0 until (arr?.length() ?: 0)).map { arr!!.optInt(it) }.toSet()
        val c = Calendar.getInstance().apply { timeInMillis = now; set(Calendar.HOUR_OF_DAY, h); set(Calendar.MINUTE, min); set(Calendar.SECOND, 0); set(Calendar.MILLISECOND, 0) }
        for (i in 0..7) {
            if (c.timeInMillis > now + 30_000 && (days.isEmpty() || (c.get(Calendar.DAY_OF_WEEK) - 1) in days)) return c.timeInMillis
            c.add(Calendar.DAY_OF_MONTH, 1)
        }
        return 0
    }

    private fun intent(ctx: Context): PendingIntent {
        val i = Intent(ctx, MainActivity::class.java)
            .putExtra("routine", true)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
        // 안드로이드 14+: 만든 쪽(이 앱)이 백그라운드 화면 띄우기를 허용한다고 밝혀 둠
        val opts = if (Build.VERSION.SDK_INT >= 34)
            ActivityOptions.makeBasic().setPendingIntentCreatorBackgroundActivityStartMode(ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOWED).toBundle()
        else null
        return PendingIntent.getActivity(ctx, REQ, i, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE, opts)
    }

    fun schedule(ctx: Context) {
        val am = ctx.getSystemService(AlarmManager::class.java) ?: return
        val pi = intent(ctx)
        am.cancel(pi)
        val at = nextAt(ctx)
        if (at == 0L) return
        val exact = Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms()
        if (exact) am.setAlarmClock(AlarmManager.AlarmClockInfo(at, pi), pi)
        else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi)   // 정확한 알람 권한이 없으면 몇 분 늦을 수 있음
    }
}

/** 재부팅·앱 업데이트 뒤 알람 다시 걸기 */
class BootReceiver : BroadcastReceiver() {
    override fun onReceive(ctx: Context, intent: Intent) { Routine.schedule(ctx) }
}
