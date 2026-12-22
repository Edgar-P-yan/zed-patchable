#import <Cocoa/Cocoa.h>

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        NSDictionary *info = NSBundle.mainBundle.infoDictionary;
        NSString *root = info[@"PatchableRoot"];
        NSString *channel = info[@"PatchableChannel"];
        NSString *file = [root stringByAppendingPathComponent:@"selection.json"];
        NSData *data = [NSData dataWithContentsOfFile:file];
        NSDictionary *selection = data ? [NSJSONSerialization JSONObjectWithData:data options:0 error:nil] : nil;
        if (argc == 2 && !strcmp(argv[1], "--source")) {
            NSString *source = selection[@"source"];
            if (source) puts(source.fileSystemRepresentation);
            return source ? 0 : 1;
        }
        NSString *relative = selection[channel][@"path"];
        NSString *path = relative ? [root stringByAppendingPathComponent:relative] : nil;
        BOOL available = path && [NSFileManager.defaultManager fileExistsAtPath:path];
        if (argc == 2 && !strcmp(argv[1], "--resolve")) {
            if (available) puts(path.fileSystemRepresentation);
            return available ? 0 : 1;
        }
        if (available && [NSWorkspace.sharedWorkspace openURL:[NSURL fileURLWithPath:path]]) {
            return 0;
        }
        [NSApplication.sharedApplication activateIgnoringOtherApps:YES];
        NSAlert *alert = [[NSAlert alloc] init];
        alert.messageText = [NSString stringWithFormat:@"Cannot open %@", info[@"CFBundleName"]];
        alert.informativeText = [channel isEqualToString:@"stable"]
            ? @"Try Zed Patchable Dev first. To install the tested commit, run patchable/zed install --approved in the fork."
            : @"Run patchable/zed setup in the fork to prepare Dev.";
        [alert runModal];
        return 1;
    }
}
