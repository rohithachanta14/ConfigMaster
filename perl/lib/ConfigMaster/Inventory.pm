package ConfigMaster::Inventory;

use strict;
use warnings;
use YAML::XS qw(LoadFile);
use ConfigMaster::Device;

sub new {
    my ($class, $path) = @_;
    my $data = LoadFile($path);
    my @devices;

    for my $entry (@{ $data->{devices} // [] }) {
        push @devices, ConfigMaster::Device->new($entry);
    }

    return bless {
        path    => $path,
        data    => $data,
        devices => \@devices,
    }, $class;
}

sub devices { return @{ $_[0]->{devices} } }

sub groups { return $_[0]->{data}{groups} // {} }

sub get_device {
    my ($self, $name) = @_;
    for my $d ($self->devices) {
        return $d if $d->name eq $name;
    }
    return;
}

sub get_group {
    my ($self, $group_name) = @_;
    my $members = $self->{data}{groups}{$group_name} // [];
    my %member_set = map { $_ => 1 } @$members;
    return grep { $member_set{ $_->name } } $self->devices;
}

1;
