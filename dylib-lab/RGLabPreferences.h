#import <Foundation/Foundation.h>

NS_ASSUME_NONNULL_BEGIN
@interface RGLabPreferences : NSObject
@property(nonatomic) BOOL demoEnabled;
@property(nonatomic) BOOL hapticsEnabled;
@property(nonatomic) NSInteger accent;
@property(nonatomic) NSInteger searchEngine;
+ (NSArray<NSString *> *)searchEngineNames;
- (nullable NSURL *)searchURLForQuery:(NSString *)query;
- (instancetype)initWithDefaults:(NSUserDefaults *)defaults;
- (void)reset;
@end
NS_ASSUME_NONNULL_END
