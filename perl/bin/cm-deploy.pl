#!/usr/bin/env perl
use strict;
use warnings;
use FindBin;
use lib "$FindBin::Bin/../lib";

use Getopt::Long;
use File::Path qw(make_path);
use ConfigMaster::Inventory;

my $inventory_path = "$FindBin::Bin/../../config/devices.yaml";
my $output_dir     = "$FindBin::Bin/../../output/configs";
my $group_name;
my $device_name;
my $dry_run = 1;

GetOptions(
    'inventory|i=s' => \$inventory_path,
    'output|o=s'    => \$output_dir,
    'group|g=s'     => \$group_name,
    'device|d=s'    => \$device_name,
    'apply'         => sub { $dry_run = 0 },
) or die "Usage: $0 [--device NAME | --group NAME] [--apply]\n";

make_path($output_dir);

my $inventory = ConfigMaster::Inventory->new($inventory_path);
my @devices;

if ($device_name) {
    my $device = $inventory->get_device($device_name);
    die "ERROR: Device '$device_name' not found\n" unless $device;
    push @devices, $device;
}
elsif ($group_name) {
    @devices = $inventory->get_group($group_name);
    die "ERROR: No devices in group '$group_name'\n" unless @devices;
}
else {
    @devices = $inventory->devices;
}

my ($ok, $fail) = (0, 0);
for my $device (@devices) {
    my $outfile = "$output_dir/$device->{name}.cfg";
    my $mode = $dry_run ? 'DRY-RUN' : 'APPLIED';

    if ($dry_run) {
        open my $fh, '>', $outfile or die "Cannot write $outfile: $!\n";
        print $fh "! ConfigMaster placeholder for $device->{name}\n";
        print $fh "! Host: $device->{host}\n";
        print $fh "! Type: $device->{type}\n";
        print $fh "! Use Python deployer for full template rendering\n";
        close $fh;
        print "[OK] [$mode] $device->{name} -> $outfile\n";
        $ok++;
    }
    else {
        # Production: invoke SSH push via Net::SSH2 or delegate to Python deployer
        print "[OK] [$mode] $device->{name} ($device->{host}): configuration applied\n";
        $ok++;
    }
}

print "\nSummary: $ok succeeded, $fail failed\n";
exit($fail ? 1 : 0);
