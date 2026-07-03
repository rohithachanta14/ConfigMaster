#!/usr/bin/env perl
use strict;
use warnings;
use FindBin;
use lib "$FindBin::Bin/../lib";

use Getopt::Long;
use ConfigMaster::Inventory;
use ConfigMaster::Validator;

my $inventory_path = "$FindBin::Bin/../../config/devices.yaml";
my $standards_path = "$FindBin::Bin/../../config/standards/baseline.yaml";
my $device_name;
my $verbose = 0;

GetOptions(
    'inventory|i=s' => \$inventory_path,
    'standards|s=s' => \$standards_path,
    'device|d=s'    => \$device_name,
    'verbose|v'     => \$verbose,
) or die "Usage: $0 [--inventory PATH] [--standards PATH] [--device NAME]\n";

my $inventory = ConfigMaster::Inventory->new($inventory_path);
my $validator = ConfigMaster::Validator->new($standards_path);

my @results;
if ($device_name) {
    my $device = $inventory->get_device($device_name);
    die "ERROR: Device '$device_name' not found\n" unless $device;
    push @results, $validator->validate_device($device);
}
else {
    @results = $validator->validate_inventory($inventory);
}

my ($passed, $failed, $warned) = (0, 0, 0);
for my $result (@results) {
    if ($result->{passed}) {
        $passed++;
        print "[PASS] $result->{device}\n";
    }
    else {
        $failed++;
        print "[FAIL] $result->{device}\n";
        print "  ERROR: $_\n" for @{ $result->{errors} };
    }
    if ($verbose) {
        for my $warn (@{ $result->{warnings} }) {
            print "  WARN: $warn\n";
            $warned++;
        }
    }
}

print "\nSummary: $passed passed, $failed failed, $warned warnings\n";
exit($failed ? 1 : 0);
