#import <Foundation/Foundation.h>
#import "RGLabPreferences.h"

static void check(BOOL condition, NSString *name) {
    if (!condition) {
        NSLog(@"FAIL: %@", name);
        exit(1);
    }
}

int main(void) {
    @autoreleasepool {
        NSString *suite = [@"org.ruslangram.lab.test." stringByAppendingString:NSUUID.UUID.UUIDString];
        NSUserDefaults *defaults = [[NSUserDefaults alloc] initWithSuiteName:suite];
        RGLabPreferences *prefs = [[RGLabPreferences alloc] initWithDefaults:defaults];
        check(!prefs.demoEnabled && prefs.hapticsEnabled && prefs.accent == 0, @"default values");
        prefs.demoEnabled = YES;
        prefs.hapticsEnabled = NO;
        prefs.accent = 2;
        prefs.searchEngine = 3;
        [defaults setObject:@"unrelated" forKey:@"unrelated.setting"];
        RGLabPreferences *reopened = [[RGLabPreferences alloc] initWithDefaults:[[NSUserDefaults alloc] initWithSuiteName:suite]];
        check(reopened.demoEnabled && !reopened.hapticsEnabled && reopened.accent == 2, @"persistent values");
        check(reopened.searchEngine == 3, @"persistent search provider");
        NSArray *hosts = @[@"www.google.com", @"duckduckgo.com", @"www.bing.com", @"yandex.com", @"search.brave.com"];
        for (NSInteger i = 0; i < 5; i++) {
            reopened.searchEngine = i;
            NSURLComponents *url = [NSURLComponents componentsWithURL:[reopened searchURLForQuery:@"Привет & test?"] resolvingAgainstBaseURL:NO];
            check([url.scheme isEqualToString:@"https"] && [url.host isEqualToString:hosts[i]], @"expected HTTPS provider");
            check(url.queryItems.count == 1 && [url.queryItems.firstObject.name isEqualToString:i == 3 ? @"text" : @"q"], @"query parameter");
            check([url.queryItems.firstObject.value isEqualToString:@"Привет & test?"], @"query escaping");
        }
        check([reopened searchURLForQuery:@"  "] == nil, @"empty query rejected");
        reopened.searchEngine = 99;
        check(reopened.searchEngine == 0, @"invalid provider fallback");
        reopened.searchEngine = 4;
        reopened.accent = 50;
        check(reopened.accent == 0, @"invalid accent");
        reopened.accent = 1;
        [reopened reset];
        check(!reopened.demoEnabled && reopened.hapticsEnabled && reopened.accent == 0 && reopened.searchEngine == 0, @"reset defaults");
        check([[defaults stringForKey:@"unrelated.setting"] isEqualToString:@"unrelated"], @"unrelated setting untouched");
        [defaults removePersistentDomainForName:suite];
        NSLog(@"PASS: Lab preferences, persistence, invalid values and scoped reset");
    }
    return 0;
}
