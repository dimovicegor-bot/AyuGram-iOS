#import <Foundation/Foundation.h>

__attribute__((visibility("default")))
const char *RuslanGramProbeVersion(void) {
    return "0.1.0";
}

__attribute__((constructor))
static void RuslanGramProbeLoad(void) {
    @autoreleasepool {
        NSBundle *bundle = NSBundle.mainBundle;
        NSString *version = [bundle objectForInfoDictionaryKey:@"CFBundleShortVersionString"];
        NSLog(@"[RuslanGramProbe] loaded: module=%s hostVersion=%@",
              RuslanGramProbeVersion(), version ?: @"unknown");
    }
}
