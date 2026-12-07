#import <UIKit/UIKit.h>
#import <os/log.h>

static BOOL shown = NO;

static void RGShowProbe(void) {
    if (shown) return;
    UIApplication *app = UIApplication.sharedApplication;
    if (app.applicationState != UIApplicationStateActive) return;
    UIWindow *window = nil;
    for (UIScene *scene in app.connectedScenes) {
        if (![scene isKindOfClass:UIWindowScene.class] ||
            scene.activationState != UISceneActivationStateForegroundActive) continue;
        for (UIWindow *candidate in ((UIWindowScene *)scene).windows) {
            if (candidate.isKeyWindow) { window = candidate; break; }
        }
        if (window) break;
    }
    UIViewController *vc = window.rootViewController;
    if (!vc || !vc.viewIfLoaded.window) return;
    while (vc.presentedViewController) vc = vc.presentedViewController;
    if ([vc isKindOfClass:UIAlertController.class] || vc.isBeingDismissed) return;
    UIAlertController *alert = [UIAlertController alertControllerWithTitle:@"RUSGRAM"
        message:@"RuslanGram.dylib loaded successfully."
        preferredStyle:UIAlertControllerStyleAlert];
    [alert addAction:[UIAlertAction actionWithTitle:@"OK" style:UIAlertActionStyleDefault handler:nil]];
    shown = YES;
    [vc presentViewController:alert animated:YES completion:nil];
}

static void RGScheduleProbe(void) {
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(2 * NSEC_PER_SEC)),
                   dispatch_get_main_queue(), ^{ RGShowProbe(); });
}

__attribute__((constructor))
static void RGInitialize(void) {
    os_log(OS_LOG_DEFAULT, "RuslanGram dylib: loaded");
    dispatch_async(dispatch_get_main_queue(), ^{
        [NSNotificationCenter.defaultCenter addObserverForName:UIApplicationDidBecomeActiveNotification
            object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *note) {
                RGScheduleProbe();
            }];
        RGScheduleProbe();
    });
}
