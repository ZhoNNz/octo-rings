package com.octorings.game;

import android.app.Activity;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.annotation.NonNull;

import com.google.android.gms.ads.AdError;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.FullScreenContentCallback;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.MobileAds;
import com.google.android.gms.ads.rewarded.RewardedAd;
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback;
import com.google.android.ump.ConsentInformation;
import com.google.android.ump.ConsentRequestParameters;
import com.google.android.ump.UserMessagingPlatform;

import java.util.concurrent.atomic.AtomicBoolean;

public class MainActivity extends Activity {
    private WebView web;
    private volatile RewardedAd rewarded;
    private boolean loading;
    private ConsentInformation consent;
    private final AtomicBoolean adsStarted = new AtomicBoolean(false);

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        web.setWebViewClient(new WebViewClient());
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setBackgroundColor(0xFF0F3E52);
        web.addJavascriptInterface(new Bridge(), "OctoNative");
        setContentView(web);
        hideBars();
        EnergyAlarm.channel(this);
        if (state != null) web.restoreState(state);
        else web.loadUrl("file:///android_asset/index.html");
        startConsent();
    }

    /* ---------- ads: consent first (UMP, needed in the EU), then AdMob rewarded ---------- */
    private void startConsent() {
        consent = UserMessagingPlatform.getConsentInformation(this);
        ConsentRequestParameters params = new ConsentRequestParameters.Builder().build();
        consent.requestConsentInfoUpdate(this, params,
            () -> UserMessagingPlatform.loadAndShowConsentFormIfRequired(this, err -> { if (consent.canRequestAds()) startAds(); }),
            err -> { if (consent.canRequestAds()) startAds(); });
        if (consent.canRequestAds()) startAds();
    }

    private void startAds() {
        if (adsStarted.getAndSet(true)) return;
        new Thread(() -> MobileAds.initialize(this, status -> runOnUiThread(this::loadRewarded))).start();
    }

    private void loadRewarded() {
        if (loading || rewarded != null) return;
        loading = true;
        RewardedAd.load(this, BuildConfig.REWARDED_ID, new AdRequest.Builder().build(), new RewardedAdLoadCallback() {
            @Override public void onAdLoaded(@NonNull RewardedAd ad) { rewarded = ad; loading = false; }
            @Override public void onAdFailedToLoad(@NonNull LoadAdError e) { rewarded = null; loading = false; }
        });
    }

    private void showRewarded() {
        RewardedAd ad = rewarded;
        if (ad == null) { result(false); if (adsStarted.get()) loadRewarded(); return; }
        final boolean[] earned = {false};
        ad.setFullScreenContentCallback(new FullScreenContentCallback() {
            @Override public void onAdDismissedFullScreenContent() { rewarded = null; result(earned[0]); loadRewarded(); hideBars(); }
            @Override public void onAdFailedToShowFullScreenContent(@NonNull AdError e) { rewarded = null; result(false); loadRewarded(); }
        });
        ad.show(this, item -> earned[0] = true);
    }

    private void result(boolean ok) {
        runOnUiThread(() -> web.evaluateJavascript("window.octoAdResult && octoAdResult(" + ok + ")", null));
    }

    /** Methods the game calls as window.OctoNative.* */
    private class Bridge {
        @JavascriptInterface public void showRewarded() { runOnUiThread(MainActivity.this::showRewarded); }
        @JavascriptInterface public boolean adReady() { return rewarded != null; }
        @JavascriptInterface public void scheduleEnergy(String at, String title, String body) {
            try { EnergyAlarm.schedule(MainActivity.this, Long.parseLong(at), title, body); } catch (NumberFormatException ignored) {}
        }
        @JavascriptInterface public void cancelEnergy() { EnergyAlarm.cancel(MainActivity.this); }
        @JavascriptInterface public boolean canNotify() { return EnergyAlarm.allowed(MainActivity.this); }
        @JavascriptInterface public void askNotify() {
            if (Build.VERSION.SDK_INT >= 33 && !EnergyAlarm.allowed(MainActivity.this))
                runOnUiThread(() -> requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 7));
        }
        @JavascriptInterface public boolean privacyRequired() {
            return consent != null && consent.getPrivacyOptionsRequirementStatus() == ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED;
        }
        @JavascriptInterface public void privacyOptions() {
            runOnUiThread(() -> UserMessagingPlatform.showPrivacyOptionsForm(MainActivity.this, err -> {}));
        }
    }

    private void hideBars() {
        web.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
            | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
            | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
    }

    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) hideBars(); }
    @Override protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); web.saveState(out); }
    @Override protected void onPause() {
        super.onPause(); EnergyAlarm.foreground = false; web.onPause();
        web.evaluateJavascript("document.dispatchEvent(new Event('visibilitychange'))", null);
    }
    @Override protected void onResume() { super.onResume(); EnergyAlarm.foreground = true; web.onResume(); }
    @Override public void onBackPressed() {
        web.evaluateJavascript("window.octoBack && window.octoBack()", new ValueCallback<String>() {
            @Override public void onReceiveValue(String v) { if (!"true".equals(v)) finish(); }
        });
    }
}
