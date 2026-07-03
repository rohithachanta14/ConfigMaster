package ConfigMaster::Validator;

use strict;
use warnings;
use YAML::XS qw(LoadFile);

sub new {
    my ($class, $path) = @_;
    my $standards = LoadFile($path);
    return bless { standards => $standards }, $class;
}

sub validate_device {
    my ($self, $device) = @_;
    my @errors;
    my @warnings;

    my $type_rules = $self->{standards}{device_types}{ $device->type } // {};

    for my $field (@{ $type_rules->{required} // [] }) {
        unless (exists $device->vars->{$field}) {
            push @errors, "Missing required field '$field' for type '" . $device->type . "'";
        }
    }

    my $naming = $self->{standards}{naming} // {};
    if (my $pattern = $naming->{hostname_pattern}) {
        unless ($device->name =~ /$pattern/) {
            push @warnings, "Hostname '" . $device->name . "' does not match pattern '$pattern'";
        }
    }

    if ($device->type eq 'switch') {
        my $vlans = $device->vars->{vlans} // [];
        my $min = $type_rules->{min_vlans} // 0;
        if (@$vlans < $min) {
            push @errors, "Switch requires at least $min VLANs, found " . scalar(@$vlans);
        }
        if ($type_rules->{port_security_required} && !$device->vars->{port_security}) {
            push @errors, 'Port security is required but not enabled';
        }
    }
    elsif ($device->type eq 'router') {
        my $ifaces = $device->vars->{interfaces} // [];
        my $min = $type_rules->{min_interfaces} // 0;
        if (@$ifaces < $min) {
            push @errors, "Router requires at least $min interfaces, found " . scalar(@$ifaces);
        }
    }
    elsif ($device->type eq 'firewall') {
        my $zones = $device->vars->{zones} // [];
        my $min = $type_rules->{min_zones} // 0;
        if (@$zones < $min) {
            push @errors, "Firewall requires at least $min zones, found " . scalar(@$zones);
        }
    }

    return {
        device   => $device->name,
        passed   => (@errors == 0),
        errors   => \@errors,
        warnings => \@warnings,
    };
}

sub validate_inventory {
    my ($self, $inventory) = @_;
    return map { $self->validate_device($_) } $inventory->devices;
}

1;
